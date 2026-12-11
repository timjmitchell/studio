# /// script
# requires-python = ">=3.11"
# ///
"""Read and write Scaler 3 presets (.s3p for the standalone app, .aupreset for Logic).

The format is undocumented; the notes are in data/user-notes/scaler-3.md. An .s3p file is the raw
plug-in state; an .aupreset is an XML plist whose `jucePluginState` holds the same bytes. So
every command accepts either.

Usage:
    uv run agents/scaler/scaler3.py dump FILE
        Scale, progression tab names, and the chords on the Main Track and each Sketch
        (start and length in beats).
    uv run agents/scaler/scaler3.py write SPEC TEMPLATE OUT [--also OUT2] [--capo N] [--dry-run]
        Copy TEMPLATE (an .s3p or .aupreset saved by Scaler 3) and replace its Main Track and
        Sketches with the song in SPEC (a progression TOML, see agents/scaler/README.md).
        OUT ending in .s3p writes the raw state; .aupreset writes a plist, which needs an
        .aupreset TEMPLATE (or --wrapper SOME.aupreset) for its outer keys.
        --capo N writes the written key for a capo at fret N: every note and the scale move down
        N semitones, so Scaler shows the capo's chord names (Gm with --capo 1 shows F#m). Scaler
        names chords from their notes, so nothing else changes. Transpose the instruments in the
        host to sound in the concert key.
    uv run agents/scaler/scaler3.py unwrap IN.aupreset OUT.s3p
    uv run agents/scaler/scaler3.py wrap IN.s3p OUT.aupreset --wrapper SOME.aupreset

Never overwrites: every write refuses if the output exists. The tempo isn't stored; Scaler 3
follows the host, or its own transport in the standalone app.
"""

import argparse
import base64
import copy
import hashlib
import plistlib
import struct
import sys
import tomllib
from pathlib import Path

BEAT = 960  # ticks per quarter note; 3840 = one bar of 4/4
HEADER = b"SCLR30000001.001"
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
STD_GUITAR = [40, 45, 50, 55, 59, 64]  # E2 A2 D3 G3 B3 E4

# Scale ids are shared with Scaler 2 (🧪 2026-12-04). Pair = "<root id>,<type id>".
# Root ids are from the note table built into the Scaler 3 binary (👁 2026-12-05); it lists
# E as e9e30a0e…, the root of the E phrygian pair, and G as 2e88c13b…, of the G major pair.
ROOTS = {
    "C": "ad72b5cb571e401ba882a686c8bdaec6", "Db": "d7e9a48fe82d4e1993a45123578431ca",
    "D": "cea7d06c355e40898945b2b5091824f8", "Eb": "43540aa426e74d4d81e643405d2e4b28",
    "E": "e9e30a0e2d8b43f08801f8ac9e202093", "F": "2a1ee224831947238f154e83eb21f3c4",
    "Gb": "992a4689fcbe4823bc03b011f4734aa9", "G": "2e88c13b77fd4677a5aaab3b891467ed",
    "Ab": "44ecbf63c6de405c8386b33b8eb6a115", "A": "86cbd097512843ebb0776bb6bcc9c99d",
    "Bb": "3fc5a0657e114800ae45124b141bccac", "B": "dfd64d32792744aa8da1f2a3858a3a1d",
}
MAJOR = "92345c1c9f7049c7b65fbd1f80e30451"  # "MAJOR", alt name Ionian mode, in the binary's scale table
MINOR = "b9bb825f0df4416f876992677abfdc94"  # "Minor scale", alt names Natural Minor, Aeolian mode (👁 2026-12-05)
SCALES = {f"{r} major": f"{i},{MAJOR}" for r, i in ROOTS.items()}
SCALES |= {f"{r} minor": f"{i},{MINOR}" for r, i in ROOTS.items()}
for _sharp, _flat in [("C#", "Db"), ("D#", "Eb"), ("F#", "Gb"), ("G#", "Ab"), ("A#", "Bb")]:
    for _kind in ("major", "minor"):
        SCALES[f"{_sharp} {_kind}"] = SCALES[f"{_flat} {_kind}"]
SCALES["E phrygian"] = "e9e30a0e2d8b43f08801f8ac9e202093,8cb35132182f4ce493924a17efb99801"


# ---------- outer layer: JUCE ValueTree, binary ----------------------------------------------

def _cint_r(b, p):
    n = b[p]
    neg, n = n & 0x80, n & 0x7F
    v = int.from_bytes(b[p + 1:p + 1 + n], "little")
    return (-v if neg else v), p + 1 + n


def _cint_w(v):
    neg, v = v < 0, abs(v)
    raw = v.to_bytes((v.bit_length() + 7) // 8, "little") if v else b""
    return bytes([len(raw) | (0x80 if neg else 0)]) + raw


def _cstr_r(b, p):
    e = b.index(b"\0", p)
    return b[p:e].decode("utf-8"), e + 1


def _vt_read(b, p):
    name, p = _cstr_r(b, p)
    n, p = _cint_r(b, p)
    props = []
    for _ in range(n):
        k, p = _cstr_r(b, p)
        size, p = _cint_r(b, p)
        props.append([k, b[p:p + size]])  # raw var bytes: marker + payload
        p += size
    nc, p = _cint_r(b, p)
    kids = []
    for _ in range(nc):
        c, p = _vt_read(b, p)
        kids.append(c)
    return [name, props, kids], p


def _vt_write(node):
    name, props, kids = node
    out = name.encode() + b"\0" + _cint_w(len(props))
    for k, raw in props:
        out += k.encode() + b"\0" + _cint_w(len(raw)) + raw
    out += _cint_w(len(kids))
    return out + b"".join(_vt_write(c) for c in kids)


def _child(node, name):
    return next(c for c in node[2] if c[0] == name)


def _get_str(node, key):
    raw = next(v for k, v in node[1] if k == key)
    assert raw[:1] == b"\x05", f"{key} is not a string"
    return raw[1:].rstrip(b"\0").decode("utf-8")


def _set_str(node, key, value):
    raw = b"\x05" + value.encode("utf-8") + b"\0"
    for kv in node[1]:
        if kv[0] == key:
            kv[1] = raw
            return
    node[1].append([key, raw])


def state_read(b: bytes):
    if b[:16] != HEADER:
        sys.exit(f"not a Scaler 3 state (header {b[:16]!r})")
    root, p = _vt_read(b, 16)
    assert p == len(b), "trailing bytes after state"
    return root


def state_write(root) -> bytes:
    return HEADER + _vt_write(root)


# ---------- inner layer: Sequencer blobs (sha256 hex + typed key/value tree) ---------------

class T:
    """A value with its type code, so it is written back exactly as read."""
    __slots__ = ("t", "v")

    def __init__(self, t, v):
        self.t, self.v = t, v


class _R:
    def __init__(self, b):
        self.b, self.p = b, 64

    def u32(self):
        self.p += 4
        return struct.unpack_from("<I", self.b, self.p - 4)[0]

    def u64(self):
        self.p += 8
        return struct.unpack_from("<Q", self.b, self.p - 8)[0]

    def text(self):
        n = self.u64()
        self.p += n
        return self.b[self.p - n:self.p].decode("utf-8")

    def _fixed(self, fmt, size):
        self.p += size
        return struct.unpack_from(fmt, self.b, self.p - size)[0]

    def val(self, t):
        if t == 1: return self._fixed("<B", 1)         # bool
        if t == 2: return self._fixed("<b", 1)         # int8
        if t == 3: return self._fixed("<i", 4)         # int32
        if t == 4: return self._fixed("<I", 4)         # uint32
        if t == 5: return self._fixed("<f", 4)         # float32
        if t == 6: return self._fixed("<d", 8)         # float64
        if t in (7, 13): return self.text()            # string, uuid string
        if t == 8: return self.obj()                   # object
        if t == 9: return [self.obj() for _ in range(self.u64())]  # array of objects
        if t == 11:                                    # bytes
            n = self.u64()
            self.p += n
            return self.b[self.p - n:self.p]
        if t == 12:                                    # int32 array
            n = self.u64()
            self.p += 4 * n
            return list(struct.unpack_from(f"<{n}i", self.b, self.p - 4 * n))
        raise ValueError(f"unknown type {t} at {self.p - 4:#x}")

    def obj(self):
        d = {}
        for _ in range(self.u64()):
            k = self.text()
            t = self.u32()
            d[k] = T(t, self.val(t))
        return d


def _w_val(t, v):
    fixed = {1: "<B", 2: "<b", 3: "<i", 4: "<I", 5: "<f", 6: "<d"}
    if t in fixed: return struct.pack(fixed[t], v)
    if t in (7, 13):
        e = v.encode("utf-8")
        return struct.pack("<Q", len(e)) + e
    if t == 8: return _w_obj(v)
    if t == 9: return struct.pack("<Q", len(v)) + b"".join(_w_obj(o) for o in v)
    if t == 11: return struct.pack("<Q", len(v)) + v
    if t == 12: return struct.pack("<Q", len(v)) + struct.pack(f"<{len(v)}i", *v)
    raise ValueError(t)


def _w_obj(d):
    out = struct.pack("<Q", len(d))
    for k, tv in d.items():
        e = k.encode("utf-8")
        out += struct.pack("<Q", len(e)) + e + struct.pack("<I", tv.t) + _w_val(tv.t, tv.v)
    return out


def blob_read(b64: str):
    raw = base64.b64decode(b64)
    r = _R(raw)
    d = r.obj()
    assert r.p == len(raw), "trailing bytes in blob"
    assert hashlib.sha256(raw[64:]).hexdigest().encode() == raw[:64], "blob checksum mismatch"
    return d


def blob_write(d) -> str:
    body = _w_obj(d)
    return base64.b64encode(hashlib.sha256(body).hexdigest().encode() + body).decode()


# ---------- files -----------------------------------------------------------------------------

def load(path: Path):
    """Return (state bytes, plist dict or None)."""
    raw = path.read_bytes()
    if raw[:16] == HEADER:
        return raw, None
    p = plistlib.loads(raw)
    return p["jucePluginState"], p


def write_new(path: Path, data: bytes):
    with path.open("xb") as f:  # never overwrite
        f.write(data)
    print(f"wrote {path}")


# ---------- reading the arrangement ------------------------------------------------------------

def arrangements(project):
    return {a["properties"].v["identifier"].v: a for a in project["arrangements"].v}


def track_chords(arr):
    clips = {c["uid"].v: c for c in arr["clips"].v}
    out = []
    for att in arr["tracks"].v[0]["attachedClips"].v:
        ti = att["clipMetaData"].v["timeInterval"].v
        notes = [n["noteKey"].v for n in clips[att["uid"].v]["clipContent"].v["notes"].v]
        out.append((ti["timeStart"].v / BEAT, ti["timeLength"].v / BEAT, notes))
    return sorted(out)


def cmd_dump(a):
    state, _ = load(a.file)
    root = state_read(state)
    project = blob_read(_get_str(_child(root, "Sequencer"), "Project"))
    sid = project["properties"].v["scaleId"].v
    name = next((n for n, v in SCALES.items() if v == sid), "unknown id")
    print(f"scale: {name} ({sid})")
    labels = _get_str(_child(root, "AdditionalCreateParameters"), "SketchLabels").split(",")
    arrs = arrangements(project)
    for ident, label in [("arrange", "Main Track")] + [(f"Sketch {i}", labels[i - 1]) for i in range(1, 8)]:
        chords = track_chords(arrs[ident])
        if not chords:
            continue
        print(f"\n{label} ({ident}):")
        for start, length, notes in chords:
            names = " ".join(f"{NAMES[n % 12]}{n // 12 - 1}" for n in notes)
            print(f"  beat {start:>5g}  +{length:<4g} {names}")


# ---------- writing a song ---------------------------------------------------------------------

def voicing_notes(shape: str, tuning=STD_GUITAR):
    """'x32010' or 'x-10-12-12-12-10' (low string first) -> MIDI notes."""
    frets = shape.split("-") if "-" in shape else list(shape)
    if len(frets) != len(tuning):
        sys.exit(f"voicing {shape!r} doesn't have {len(tuning)} strings")
    return [tuning[i] + int(f) for i, f in enumerate(frets) if f.lower() != "x"]


PITCH = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6,
         "G": 7, "G#": 8, "Ab": 8, "A": 9, "A#": 10, "Bb": 10, "B": 11}


def tuning_notes(names):
    """["Eb", "Ab", ...] low string first -> open-string MIDI notes, each the nearest to standard."""
    if len(names) != len(STD_GUITAR):
        sys.exit(f"tuning {names} needs {len(STD_GUITAR)} strings")
    out = []
    for std, name in zip(STD_GUITAR, names):
        d = (PITCH[name] - std) % 12
        out.append(std + (d - 12 if d > 6 else d))
    return out


def load_spec(path: Path):
    """Returns spec, sections [(name, [(notes, beats)], lane)], timeline.
    lane: None = derive the Sketch Lane from the chords; [] = no lane; else a list of notes."""
    spec = tomllib.loads(path.read_text())
    tuning = tuning_notes(spec["tuning"]) if "tuning" in spec else STD_GUITAR
    voicings = {k: voicing_notes(v, tuning) for k, v in spec["voicings"].items()}

    sections = []
    for s in spec["sections"]:
        # A section's own voicings override the song's: the same chord can change shape.
        own = {k: voicing_notes(v, tuning) for k, v in s.get("voicings", {}).items()}

        def chord(name):
            if name in own:
                return own[name]
            if name not in voicings:
                sys.exit(f"no voicing for {name!r} in {path} (section {s['name']!r})")
            return voicings[name]

        chords = []
        for item in s["chords"]:  # "Bm:4" = chord Bm for 4 beats
            name, _, beats = item.rpartition(":")
            chords.append((chord(name), float(beats)))
        # false = no lane; ["Ab", "Eb"] = one chord per Chord Duration; "Ab:2" = Ab for 2 beats,
        # written once per Chord Duration (a timed loop shorter than the section)
        lane = s.get("lane")
        if lane is not None:
            unit = float(spec.get("lane_beats", 4))
            out = []
            for item in lane or []:
                name, _, beats = item.rpartition(":") if ":" in item else (item, "", "")
                n = float(beats) / unit if beats else 1
                if n != int(n) or n < 1:
                    sys.exit(f"{s['name']}: lane chord {item!r} doesn't fit {unit:g}-beat lane chords")
                out += [chord(name)] * int(n)
            lane = out
        sections.append((s["name"], chords, lane))
    timeline = spec.get("timeline") or [n for n, _, _ in sections]
    return spec, sections, timeline


class Builder:
    def __init__(self, project):
        self.project = project
        self.arrs = arrangements(project)
        self.transforms = project["transforms"].v
        self.by_uid = {t["uid"].v: t for t in self.transforms}
        main = self.arrs["arrange"]
        track = main["tracks"].v[0]
        attached = {c["uid"].v: c for c in track["attachedClips"].v}
        tmpl = next((c for c in main["clips"].v if c["uid"].v in attached), None)
        if tmpl is None:
            sys.exit("template has no chord on its Main Track; save it with at least one chord")
        self.tmpl = copy.deepcopy(tmpl)
        self.tmpl_attach = copy.deepcopy(attached[tmpl["uid"].v])
        self.tmpl_tr = list(tmpl["clipContent"].v["attachedTransforms"].v)
        self.tmpl_tr_objs = {u: copy.deepcopy(self.by_uid[u]) for u in self.tmpl_tr}
        self.shared = {u for u in self.tmpl_tr
                       if "global" in self.by_uid[u]["properties"].v and self.by_uid[u]["properties"].v["global"].v}
        self.next_clip = max([100] + [c["uid"].v for a in self.arrs.values() for c in a["clips"].v]) + 1
        self.next_tr = max([1000] + list(self.by_uid)) + 1

    def clear(self, arr):
        """Remove an arrangement's clips and the transforms only they use."""
        private = set()
        for c in arr["clips"].v:
            private |= set(c["clipContent"].v["attachedTransforms"].v)
        for other in self.arrs.values():
            if other is not arr:
                for c in other["clips"].v:
                    private -= set(c["clipContent"].v["attachedTransforms"].v)
        private -= self.shared
        arr["clips"].v.clear()
        arr["tracks"].v[0]["attachedClips"].v.clear()
        self.transforms[:] = [t for t in self.transforms if t["uid"].v not in private]

    def add(self, arr, start, length, notes):
        track = arr["tracks"].v[0]
        cuid = self.next_clip
        self.next_clip += 1
        clip = copy.deepcopy(self.tmpl)
        clip["uid"].v = cuid
        refs = []
        for u in self.tmpl_tr:
            if u in self.shared:
                refs.append(u)
                continue
            t = copy.deepcopy(self.tmpl_tr_objs[u])
            t["uid"].v = self.next_tr
            if t["transformType"].v == "masterTransform":
                pr = t["properties"].v
                pr["arrangementUid"].v, pr["clipUid"].v, pr["trackUid"].v = arr["uid"].v, cuid, track["uid"].v
            self.transforms.append(t)
            refs.append(self.next_tr)
            self.next_tr += 1
        content = clip["clipContent"].v
        content["attachedTransforms"].v = refs
        note_tmpl = content["notes"].v[0]
        content["notes"].v = []
        for i, key in enumerate(notes, 1):
            n = copy.deepcopy(note_tmpl)
            n["noteKey"].v, n["uid"].v = key, i
            content["notes"].v.append(n)
        arr["clips"].v.append(clip)
        att = copy.deepcopy(self.tmpl_attach)
        att["uid"].v = cuid
        ti = att["clipMetaData"].v["timeInterval"].v
        ti["timeStart"].v, ti["timeLength"].v = float(start * BEAT), float(length * BEAT)
        track["attachedClips"].v.append(att)


def cmd_write(a):
    spec, sections, timeline = load_spec(a.spec)
    if a.capo:
        shift = lambda ns: [n - a.capo for n in ns]
        sections = [(n, [(shift(ns), b) for ns, b in c], None if l is None else [shift(ns) for ns in l])
                    for n, c, l in sections]
        if spec.get("scale"):
            root, _, kind = spec["scale"].partition(" ")
            spec["scale"] = f"{NAMES[(PITCH[root] - a.capo) % 12]} {kind}"
    lanes = [(n, c, l) for n, c, l in sections if l != []]
    if len(lanes) > 7:
        sys.exit(f"Scaler 3 has 7 Sketch Lanes; the spec has {len(lanes)} (set lane = false on some)")
    state, wrapper = load(a.template)
    if a.wrapper:
        _, wrapper = load(a.wrapper)
    root = state_read(state)
    seq = _child(root, "Sequencer")
    project = blob_read(_get_str(seq, "Project"))
    b = Builder(project)
    for ident in ["arrange"] + [f"Sketch {i}" for i in range(1, 8)]:
        b.clear(b.arrs[ident])

    by_name = {n: c for n, c, _ in sections}
    # With DAW Sync, Scaler's Main Track follows the host's bar position, so the song starts at
    # start_bar (the host bar of the song's bar 1); 4/4 assumed.
    pos = (int(spec.get("start_bar", 1)) - 1) * 4.0
    for name in timeline:
        if name not in by_name:
            sys.exit(f"timeline names unknown section {name!r}")
        for notes, beats in by_name[name]:
            b.add(b.arrs["arrange"], pos, beats, notes)
            pos += beats
    # A Sketch Lane plays each chord for the Chord Duration, so a longer chord is repeated.
    unit = float(spec.get("lane_beats", 4))
    for i, (name, chords, given) in enumerate(lanes, 1):
        lane = given or []
        for notes, beats in ([] if given else chords):
            n = beats / unit
            if n != int(n) or n < 1:
                sys.exit(f"{name}: a {beats:g}-beat chord doesn't fit lanes of {unit:g}-beat chords; "
                         "give the section a lane list")
            lane += [notes] * int(n)
        if len(lane) > 8:
            sys.exit(f"{name}: {len(lane)} chords at {unit:g} beats each; a Sketch Lane holds 8")
        for j, notes in enumerate(lane):
            b.add(b.arrs[f"Sketch {i}"], j * unit, unit, notes)

    scale = spec.get("scale")
    if scale:
        sid = SCALES.get(scale) or spec.get("scale_id")
        if not sid:
            sys.exit(f"scale {scale!r} has no known id; add it to SCALES or give scale_id")
        project["properties"].v["scaleId"].v = sid
        _set_str(_child(root, "AdditionalBrowseParameters"), "SelectedScaleUuid", sid)
    labels = [n for n, _, _ in lanes] + [f"Progression {i}" for i in range(len(lanes) + 1, 8)]
    _set_str(_child(root, "AdditionalCreateParameters"), "SketchLabels", ",".join(labels))
    _set_str(seq, "Project", blob_write(project))
    out_state = state_write(root)

    # read back
    check = blob_read(_get_str(_child(state_read(out_state), "Sequencer"), "Project"))
    main = track_chords(arrangements(check)["arrange"])
    print(f"{spec.get('title', a.spec.stem)}: Main Track {len(main)} chords, "
          f"{main[-1][0] + main[-1][1]:g} beats; lanes: {', '.join(n for n, _, _ in lanes)}; scale: {scale or 'unchanged'}")
    if a.dry_run:
        return
    for out in [a.out] + ([a.also] if a.also else []):
        if out.suffix == ".s3p":
            write_new(out, out_state)
        elif out.suffix == ".aupreset":
            if wrapper is None:
                sys.exit("writing .aupreset needs an .aupreset TEMPLATE or --wrapper")
            p = dict(wrapper)
            p["jucePluginState"], p["name"] = out_state, out.stem
            write_new(out, plistlib.dumps(p))
        else:
            sys.exit(f"unknown output type {out}")


def cmd_unwrap(a):
    state, wrapper = load(a.input)
    if wrapper is None:
        sys.exit("input is already raw state")
    write_new(a.out, state)


def cmd_wrap(a):
    state, _ = load(a.input)
    _, wrapper = load(a.wrapper)
    p = dict(wrapper)
    p["jucePluginState"], p["name"] = state, a.out.stem
    write_new(a.out, plistlib.dumps(p))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("dump"); d.add_argument("file", type=Path); d.set_defaults(fn=cmd_dump)
    w = sub.add_parser("write")
    w.add_argument("spec", type=Path); w.add_argument("template", type=Path); w.add_argument("out", type=Path)
    w.add_argument("--also", type=Path); w.add_argument("--wrapper", type=Path)
    w.add_argument("--capo", type=int, default=0)
    w.add_argument("--dry-run", action="store_true"); w.set_defaults(fn=cmd_write)
    u = sub.add_parser("unwrap"); u.add_argument("input", type=Path); u.add_argument("out", type=Path); u.set_defaults(fn=cmd_unwrap)
    r = sub.add_parser("wrap"); r.add_argument("input", type=Path); r.add_argument("out", type=Path)
    r.add_argument("--wrapper", type=Path, required=True); r.set_defaults(fn=cmd_wrap)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
