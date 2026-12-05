# /// script
# requires-python = ">=3.11"
# ///
"""Read a Guitar Pro file (.gpx = GP6, .gp = GP7/8) and print what an agent needs to work
out keys and shapes: tracks, tuning, capo, key signature, tempo, sections, the pitch classes
each track plays (weighted by duration), and the fret shapes each guitar track uses per section.

Usage:
    uv run scripts/gp_read.py <file.gpx|file.gp>            # summary
    uv run scripts/gp_read.py <file> --track "guitar solo"  # also list (string, fret) per section
    uv run scripts/gp_read.py <file> --extract <dir>        # write the container's files (score.gpif, …)

Shapes are written low string → high string, x = not played, frets counted from the nut
(not from a capo). .gp3–.gp5 files need PyGuitarPro instead; this script doesn't read them.
"""

import argparse
import io
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
KEYS_WORDS = ("piano", "keys", "keyboard", "organ", "rhodes", "wurli", "clav", "synth")
DUR = {"Whole": 4, "Half": 2, "Quarter": 1, "Eighth": 0.5, "16th": 0.25, "32nd": 0.125, "64th": 0.0625}


# --- GP6 container: BCFZ (compressed) wrapping BCFS (a small sector filesystem) -------------

class _Bits:
    def __init__(self, data: bytes):
        self.d, self.pos = data, 0

    def bit(self) -> int:
        v = (self.d[self.pos >> 3] >> (7 - (self.pos & 7))) & 1
        self.pos += 1
        return v

    def msb(self, n: int) -> int:
        v = 0
        for _ in range(n):
            v = (v << 1) | self.bit()
        return v

    def lsb(self, n: int) -> int:
        v = 0
        for i in range(n):
            v |= self.bit() << i
        return v


def _bcfz(data: bytes) -> bytes:
    expected = struct.unpack("<i", data[4:8])[0]
    r, out = _Bits(data[8:]), bytearray()
    try:
        while len(out) < expected:
            if r.bit():  # back-reference
                ws = r.msb(4)
                off, size = r.lsb(ws), r.lsb(ws)
                start = len(out) - off
                for i in range(min(off, size)):
                    out.append(out[start + i])
            else:  # literal bytes
                for _ in range(r.lsb(2)):
                    out.append(r.msb(8))
    except IndexError:
        pass
    return bytes(out)


def _bcfs(data: bytes, sector: int = 0x1000) -> dict[str, bytes]:
    data, files, off = data[4:], {}, sector
    while off + 3 < len(data):
        if struct.unpack_from("<i", data, off)[0] == 2:
            name = data[off + 4: off + 131].split(b"\0")[0].decode()
            size = struct.unpack_from("<i", data, off + 0x8C)[0]
            blocks, p = [], off + 0x94
            while (b := struct.unpack_from("<i", data, p)[0]) != 0:
                blocks.append(b)
                p += 4
            files[name] = b"".join(data[b * sector:(b + 1) * sector] for b in blocks)[:size]
        off += sector
    return files


def open_container(path: Path) -> dict[str, bytes]:
    raw = path.read_bytes()
    if raw[:4] == b"BCFZ":
        return _bcfs(_bcfz(raw))
    if raw[:4] == b"BCFS":
        return _bcfs(raw)
    if raw[:2] == b"PK":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            return {Path(n).name: z.read(n) for n in z.namelist() if not n.endswith("/")}
    sys.exit(f"{path}: not a .gpx or .gp file (gp3–gp5 need PyGuitarPro)")


# --- score.gpif ---------------------------------------------------------------------------

def pname(midi: int) -> str:
    return f"{NAMES[midi % 12]}{midi // 12 - 1}"


def collect(gpif: bytes) -> dict:
    """Parse score.gpif into plain data: header facts, sections, and per track its tuning, capo,
    pitch classes by duration, and fret shapes and (string, fret) cells per section."""
    t = ET.fromstring(gpif)

    def byid(path):
        return {e.get("id"): e for e in t.findall(path)}

    bars, voices, beats = byid("./Bars/Bar"), byid("./Voices/Voice"), byid("./Beats/Beat")
    notes, rhythms = byid("./Notes/Note"), byid("./Rhythms/Rhythm")
    tracks = t.findall("./Tracks/Track")
    mbars = t.findall("./MasterBars/MasterBar")

    out = {
        "title": (t.findtext("./Score/Title") or "").strip(),
        "artist": (t.findtext("./Score/Artist") or "").strip(),
        "bars": len(mbars),
        "key_signatures": Counter(
            (int(mb.findtext("Key/AccidentalCount") or 0), mb.findtext("Key/Mode")) for mb in mbars),
        "time_signatures": Counter(mb.findtext("Time") for mb in mbars),
        "tempos": [(int(a.findtext("Bar")) + 1, a.findtext("Value").split()[0])
                   for a in t.findall("./MasterTrack/Automations/Automation") if a.findtext("Type") == "Tempo"],
    }

    sec, cur, starts = [], "?", []
    for i, mb in enumerate(mbars):
        if mb.find("Section") is not None:
            cur = (mb.findtext("Section/Text") or "").strip() or f"section@{i + 1}"
            starts.append((i + 1, cur))
        sec.append(cur)
    out["sections"] = starts

    infos = []
    for tr in tracks:
        props = {p.get("name"): p for p in tr.findall("Properties/Property")}
        if "Tuning" not in props:  # GP7 keeps tuning on the staff
            props.update({p.get("name"): p for p in tr.findall("Staves/Staff/Properties/Property")})
        tun = props.get("Tuning")
        pitches = [int(v) for v in tun.findtext("Pitches").split()] if tun is not None else None
        if pitches and len(set(pitches)) == 1:  # GP7 drum tracks carry a dummy tuning
            pitches = None
        c = props.get("CapoFret")
        infos.append({"name": (tr.findtext("Name") or "").strip(), "tuning": pitches,
                      "capo": int(c.findtext("Fret")) if c is not None else 0,
                      "hist": Counter(), "shapes": defaultdict(Counter), "cells": defaultdict(Counter)})

    for bi, mb in enumerate(mbars):
        for ti, bid in enumerate(mb.findtext("Bars").split()):
            info = infos[ti]
            if info["tuning"] is None or bid not in bars:
                continue
            for vid in (bars[bid].findtext("Voices") or "").split():
                if vid not in voices:
                    continue
                for bt in (voices[vid].findtext("Beats") or "").split():
                    b = beats[bt]
                    r = rhythms[b.find("Rhythm").get("ref")]
                    d = DUR.get(r.findtext("NoteValue"), 0.5)
                    if r.find("AugmentationDot") is not None:
                        d *= 1.5
                    shape = {}
                    for nid in (b.findtext("Notes") or "").split():
                        pr = {p.get("name"): p for p in notes[nid].findall("Properties/Property")}
                        if "String" not in pr or "Fret" not in pr:
                            continue
                        s, f = int(pr["String"].findtext("String")), int(pr["Fret"].findtext("Fret"))
                        pitch = info["tuning"][s] + info["capo"] + f
                        info["hist"][pitch % 12] += d
                        shape[s] = f
                        info["cells"][sec[bi]][(s + 1, f, NAMES[pitch % 12])] += 1
                    if len(shape) >= 3:
                        n = len(info["tuning"])
                        info["shapes"][sec[bi]][
                            "-".join(str(shape[s]) if s in shape else "x" for s in range(n))] += 1
    out["tracks"] = infos
    return out


def events(gpif: bytes) -> dict:
    """Timed notes for chord and part analysis. Returns {"tracks": [{name, tuning, capo, bass}],
    "bars": [(start, length, section)], "notes": [(track, start, dur, midi)]}, times in quarter
    notes from the start of the song. Tied notes are merged into the note they continue."""
    t = ET.fromstring(gpif)

    def byid(path):
        return {e.get("id"): e for e in t.findall(path)}

    bars, voices, beats = byid("./Bars/Bar"), byid("./Voices/Voice"), byid("./Beats/Beat")
    notes, rhythms = byid("./Notes/Note"), byid("./Rhythms/Rhythm")
    g = collect(gpif)
    tracks = [{"name": i["name"], "tuning": i["tuning"], "capo": i["capo"],
               "bass": i["tuning"] is not None and ("bass" in i["name"].lower() or min(i["tuning"]) < 36),
               "keys": any(k in i["name"].lower() for k in KEYS_WORDS)}
              for i in g["tracks"]]
    out_bars, out, pos, cur = [], [], 0.0, None
    open_ties = {}  # (track, string) -> index in out
    for bi, mb in enumerate(t.findall("./MasterBars/MasterBar")):
        if mb.find("Section") is not None:
            cur = (mb.findtext("Section/Text") or "").strip() or f"section@{bi + 1}"
        num, den = (int(x) for x in (mb.findtext("Time") or "4/4").split("/"))
        length = num * 4 / den
        out_bars.append((pos, length, cur))
        for ti, bid in enumerate(mb.findtext("Bars").split()):
            info = tracks[ti]
            if info["tuning"] is None or bid not in bars:
                continue
            for vid in (bars[bid].findtext("Voices") or "").split():
                if vid not in voices:
                    continue
                at = pos
                for bt in (voices[vid].findtext("Beats") or "").split():
                    b = beats[bt]
                    r = rhythms[b.find("Rhythm").get("ref")]
                    d = DUR.get(r.findtext("NoteValue"), 0.5)
                    if r.find("AugmentationDot") is not None:
                        d *= 1.5
                    tup = r.find("PrimaryTuplet")
                    if tup is not None:
                        d *= int(tup.get("den")) / int(tup.get("num"))
                    for nid in (b.findtext("Notes") or "").split():
                        n = notes[nid]
                        pr = {p.get("name"): p for p in n.findall("Properties/Property")}
                        if "String" not in pr or "Fret" not in pr:
                            continue
                        s = int(pr["String"].findtext("String"))
                        pitch = info["tuning"][s] + info["capo"] + int(pr["Fret"].findtext("Fret"))
                        tie = n.find("Tie")
                        if tie is not None and tie.get("destination") == "true" and (ti, s) in open_ties:
                            k = open_ties[(ti, s)]
                            tr_, st, du, mi = out[k]
                            out[k] = (tr_, st, at + d - st, mi)
                        else:
                            out.append((ti, at, d, pitch))
                            open_ties[(ti, s)] = len(out) - 1
                    at += d
        pos += length
    return {"tracks": tracks, "bars": out_bars, "notes": out}


def analyse(gpif: bytes, detail_track: str | None) -> None:
    g = collect(gpif)
    print(f"title: {g['title']}  artist: {g['artist']}")
    print(f"bars: {g['bars']}")
    print("key signature (sharps+/flats−, mode) → bars:", dict(g["key_signatures"]),
          "  ⚠ often left at the default (0, Major) by tabbers")
    print("time signature → bars:", dict(g["time_signatures"]))
    for bar, bpm in g["tempos"]:
        print(f"tempo: bar {bar}: {bpm} bpm")
    print("sections (bar, name):", g["sections"])
    for info in g["tracks"]:
        if info["tuning"] is None:
            print(f"\n== {info['name']}: no tuning (drums or other)")
            continue
        h = info["hist"]
        total = sum(h.values()) or 1
        print(f"\n== {info['name']}: tuning {[pname(p) for p in info['tuning']]} (low → high), capo {info['capo'] or 'none'}")
        print("   pitch classes by duration:", " ".join(f"{NAMES[k]} {v / total:.0%}" for k, v in h.most_common()))
        for s, c in info["shapes"].items():
            print(f"   [{s}] shapes:", ", ".join(f"{k} ×{v}" for k, v in c.most_common(6)))
        if detail_track and info["name"].lower() == detail_track.lower():
            for s, c in info["cells"].items():
                print(f"   [{s}] (string low=1, fret, note):", sorted(c))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", type=Path)
    ap.add_argument("--track", help="also list (string, fret) cells per section for this track")
    ap.add_argument("--extract", type=Path, help="write the container's files to this folder")
    a = ap.parse_args()
    files = open_container(a.file)
    if a.extract:
        a.extract.mkdir(parents=True, exist_ok=True)
        for n, b in files.items():
            (a.extract / n).write_bytes(b)
            print(f"wrote {a.extract / n} ({len(b)} bytes)")
        return
    if "score.gpif" not in files:
        sys.exit(f"no score.gpif in {a.file}; files: {list(files)}")
    analyse(files["score.gpif"], a.track)


if __name__ == "__main__":
    main()
