# /// script
# requires-python = ">=3.11"
# dependencies = ["mido", "pyguitarpro"]
# ///
"""Music theory for the studio: concert and written keys, modes, scale positions, voicings and charts.

Everything here is the notation view (what is theoretically correct). The data is in
data/theory/*.toml; the concepts and Tim's advice view are in docs/theory/. Keys are written
like "G", "Gm", "G minor", "D mixolydian", "E minor-pentatonic".

Usage:
    uv run agents/theory/theory.py written-key KEY [--capo N] [--tuning T] [--from-written]
        Concert key -> written key, the key the hand plays (or back, with --from-written). T is a tuning id
        from tunings.toml (guitar-half-step-down) or note names low to high ("Eb Ab Db Gb Bb Eb").
    uv run agents/theory/theory.py mode KEY
        Notes, degrees, the note to lean on, parent major / relative minor, brighter and darker.
    uv run agents/theory/theory.py positions KEY [--system 3nps|4nps|box] [--position N]
            [--labels notes|degrees] [--capo N] [--tuning T] [--instrument guitar|bass]
        Text fretboards for scale positions, with every name each position goes by.
    uv run agents/theory/theory.py voicing FRETS [--capo N] [--tuning T]
        Name a voicing such as xx0232 or x-10-12-12-12-10; its notes, CAGED shape and chord box.
    uv run agents/theory/theory.py voicings CHORD [--boxes] [--all]
        Voicings for a chord: the listed ones plus CAGED shapes moved up the neck.
    uv run agents/theory/theory.py chart-transpose CHART (--to-capo N | --semitones N)
            [--to-tuning T] [--out FILE]
        Rewrite a chords-over-lyrics chart for another capo or tuning, keeping chords aligned.
    uv run agents/theory/theory.py chart-compare CHART CHART...
        Check that charts for different capos and tunings sound the same chords.
    uv run agents/theory/theory.py key FILE [--notes]
        Estimate the song key from its chords: a chart (.md, source 1), or a Guitar Pro (.gp, .gpx, .gp3–.gp5)
        or MIDI file (source 2: scale from the bass or keys part, chords inferred per half bar
        for home). --notes uses note weights over all tracks instead (source 3, last resort).
    uv run agents/theory/theory.py part FILE [--track NAME] [--section NAME] [--key KEY]
        A part's own notes, centre and mode per section (GP or MIDI), read against the song key.
    uv run agents/theory/theory.py sources SONG_FOLDER | FILE... [--key KEY]
        Where the chart (*chord*.md), GP and MIDI files agree or disagree: song key, and section
        by section the chords and the notes outside the key. Best source first.

Read-only, except chart-transpose --out, which refuses to overwrite.
"""

import argparse
import math
import re
import sys
import tomllib
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "theory"
GP_SUFFIXES = (".gp", ".gpx", ".gp3", ".gp4", ".gp5")  # .gp3–.gp5 are read with PyGuitarPro


def _load(name):
    return tomllib.loads((DATA / f"{name}.toml").read_text())


MODES = {m["id"]: m for m in _load("modes")["mode"]}
SCALES = {s["id"]: s for s in _load("scales")["scale"]}
CHORDS = _load("chords")["chord"]
VOICINGS = _load("voicings")["voicing"]
TUNINGS = {t["id"]: t for t in _load("tunings")["tuning"]}
KEYS = _load("keys")["key"]

# ---------------------------------------------------------------------------------------------
# Pitch, degrees and spelling

LETTERS = "CDEFGAB"
LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
DEG_SEMI = {1: 0, 2: 2, 3: 4, 4: 5, 5: 7, 6: 9, 7: 11, 9: 14, 11: 17, 13: 21}
DEFAULT_NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]


def pc_of(name: str) -> int:
    name = name.replace("♯", "#").replace("♭", "b")
    return (LETTER_PC[name[0].upper()] + name[1:].count("#") - name[1:].count("b")) % 12


def name_of(letter: str, pc: int) -> str:
    acc = (pc - LETTER_PC[letter]) % 12
    if acc > 6:
        acc -= 12
    return letter + ("#" * acc if acc > 0 else "b" * -acc)


def deg_parts(d: str):
    m = re.fullmatch(r"(bb|b|#)?(\d+)", d)
    return {"bb": -2, "b": -1, "#": 1, None: 0}[m.group(1)], int(m.group(2))


def semi(d: str) -> int:
    acc, n = deg_parts(d)
    return DEG_SEMI[n] + acc


def spell_scale(tonic: str, degrees) -> list[str]:
    """Spell each degree with consecutive letters from the tonic (G A B C D E F#)."""
    li, t = LETTERS.index(tonic[0]), pc_of(tonic)
    out = []
    for d in degrees:
        _, n = deg_parts(d)
        out.append(name_of(LETTERS[(li + n - 1) % 7], (t + semi(d)) % 12))
    return out


def key_tonic(pc: int, minor=False) -> str:
    """The usual spelling of a major or minor key's tonic, from keys.toml (fewest accidentals)."""
    cands = [(abs(k["accidentals"]), k["accidentals"], k["minor" if minor else "major"])
             for k in KEYS if pc_of(k["minor" if minor else "major"]) == pc]
    # tie (F# / Gb major, D# / Eb minor): sharps for major, flats for minor
    cands.sort(key=lambda c: (c[0], -c[1] if not minor else c[1]))
    return cands[0][2]


MAJOR_DEGREES = MODES["ionian"]["degrees"]


def scale_info(kind, sid):
    return MODES[sid] if kind == "mode" else SCALES[sid]


def tonic_name(pc: int, kind: str, sid: str) -> str:
    """Spell a scale's tonic the way its parent key spells it (D Mixolydian, not C## Mixolydian)."""
    if kind == "mode":
        parent = key_tonic((pc + MODES[sid]["parent_major"]) % 12)
        return next(n for n in spell_scale(parent, MAJOR_DEGREES) if pc_of(n) == pc)
    return key_tonic(pc, minor="b3" in SCALES[sid]["degrees"])


def parse_key(text: str):
    """'G', 'Gm', 'G minor', 'D mixolydian', 'E minor-pentatonic' -> (pc, kind, id)."""
    m = re.fullmatch(r"\s*([A-Ga-g][#b♯♭]?)\s*(.*?)\s*", text)
    if not m:
        sys.exit(f"can't read key {text!r}")
    root, rest = m.group(1), m.group(2).lower().replace(" ", "-")
    pc = pc_of(root)
    if rest in ("", "major", "maj", "ionian"):
        return pc, "mode", "ionian"
    if rest in ("m", "min", "minor", "aeolian", "natural-minor"):
        return pc, "mode", "aeolian"
    if rest in MODES:
        return pc, "mode", rest
    for sid, s in SCALES.items():
        if rest == sid or rest in [a.replace(" ", "-") for a in s.get("aliases", [])]:
            return pc, "scale", sid
    sys.exit(f"unknown mode or scale {rest!r}; known: {', '.join(list(MODES) + list(SCALES))}")


def key_label(pc, kind, sid) -> str:
    name = tonic_name(pc, kind, sid)
    if kind == "mode" and sid == "ionian":
        return f"{name} major"
    if kind == "mode" and sid == "aeolian":
        return f"{name} minor"
    return f"{name} {scale_info(kind, sid)['name'].split(' (')[0]}"


# ---------------------------------------------------------------------------------------------
# Tunings and written keys

def tuning_for(spec: str | None, instrument="guitar"):
    """-> (midi list, offset from standard, note). Accepts an id or note names low to high."""
    std = TUNINGS[f"{instrument}-standard"]
    if not spec:
        return std["midi"], 0, ""
    if spec in TUNINGS:
        t = TUNINGS[spec]
        return t["midi"], t["offset_from_standard"], t.get("note", "")
    names = spec.replace(",", " ").split()
    if len(names) != len(std["midi"]):
        sys.exit(f"tuning {spec!r} needs {len(std['midi'])} strings for {instrument}")
    offs = []
    for n, m in zip(names, std["midi"]):
        o = (pc_of(n) - m) % 12
        offs.append(o - 12 if o > 6 else o)
    midi = [m + o for m, o in zip(std["midi"], offs)]
    if len(set(offs)) == 1:
        return midi, offs[0], ""
    if offs[0] == -2 and set(offs[1:]) == {0}:
        return midi, 0, "drop D: only the low string is lowered"
    sys.exit(f"tuning {spec!r} isn't a uniform shift of standard; open tunings aren't supported yet")


def cmd_written_key(a):
    pc, kind, sid = parse_key(a.key)
    _, off, note = tuning_for(a.tuning, a.instrument)
    shift = a.capo + off
    if a.from_written:
        concert = (pc + shift) % 12
        print(f"Written key {key_label(pc, kind, sid)} with capo {a.capo or 'none'}, tuning offset {off:+d}"
              f" → concert key {key_label(concert, kind, sid)}.")
    else:
        written = (pc - shift) % 12
        print(f"Concert key {key_label(pc, kind, sid)}; capo {a.capo or 'none'}, tuning offset {off:+d}"
              f" → written key {key_label(written, kind, sid)} (the shapes the hand plays).")
    if note:
        print(f"({note})")


# ---------------------------------------------------------------------------------------------
# Modes

def cmd_mode(a):
    pc, kind, sid = parse_key(a.key)
    s = scale_info(kind, sid)
    tn = tonic_name(pc, kind, sid)
    notes = spell_scale(tn, s["degrees"])
    print(f"{key_label(pc, kind, sid)}")
    print("  degrees: " + "  ".join(f"{d}={n}" for d, n in zip(s["degrees"], notes)))
    if kind != "mode":
        print(f"  {s.get('parent', '')}")
        return
    ch = notes[s["degrees"].index(s["characteristic"])]
    parent = key_tonic((pc + s["parent_major"]) % 12)
    rel = next(n for n in spell_scale(parent, MAJOR_DEGREES) if pc_of(n) == (pc + s["relative_minor"]) % 12)
    print(f"  note to lean on: {ch} ({s['characteristic']})")
    print(f"  parent: {parent} major = {rel} minor   (Tim: {s['tim']})")
    print(f"  brightness: {s['brightness']} of 7 (1 = Lydian, brightest)")
    by_b = {m["brightness"]: m for m in MODES.values()}
    if s["brightness"] > 1:
        b = by_b[s["brightness"] - 1]
        print(f"  one step brighter: {tn} {b['name'].split(' (')[0]} (raise the {s['lowered_from_brighter'] or '?'}; parent {key_tonic((pc + b['parent_major']) % 12)} major)")
    if s["brightness"] < 7:
        d = by_b[s["brightness"] + 1]
        print(f"  one step darker: {tn} {d['name'].split(' (')[0]} (lower the {d['lowered_from_brighter']}; parent {key_tonic((pc + d['parent_major']) % 12)} major)")


# ---------------------------------------------------------------------------------------------
# Scale positions

def position_cells(tuning, root_pc, semis, start, per_string):
    """N notes per string from scale degree `start` on the lowest string, lowest playable fret."""
    n = len(semis)
    first = (root_pc + semis[start]) % 12
    pitch = tuning[0] + (first - tuning[0]) % 12
    idx, cells = start, []
    for s in range(len(tuning)):
        for _ in range(per_string):
            cells.append((s, pitch - tuning[s], idx))
            step = (semis[(idx + 1) % n] - semis[idx]) % 12
            pitch += step
            idx = (idx + 1) % n
    return cells


def render(cells, label_of, tuning_names, title):
    lo = min(f for _, f, _ in cells)
    hi = max(f for _, f, _ in cells)
    lines = [title, "      " + "".join(f"{f:^5}" for f in range(lo, hi + 1))]
    for s in reversed(range(len(tuning_names))):
        row = []
        for f in range(lo, hi + 1):
            hit = [i for ss, ff, i in cells if ss == s and ff == f]
            row.append(f"{label_of(hit[0]):-^4}" if hit else "----")
        name = tuning_names[s].lower() if s == len(tuning_names) - 1 else tuning_names[s]
        lines.append(f"{name:>3} |" + "|".join(row) + "|")
    lines.append(f"      index finger at fret {lo}")
    return "\n".join(lines)


def other_names(kind, sid, p, n_notes, system):
    """The same hand position named from the parent major and relative minor (advice view)."""
    if kind == "mode" and n_notes == 7:
        d0 = MAJOR_DEGREES.index(next(d for d in MAJOR_DEGREES
                                      if semi(d) == (12 - MODES[sid]["parent_major"]) % 12))
        maj = (d0 + p - 1) % 7 + 1
        return maj, (d0 + p - 1 - 5) % 7 + 1
    if kind == "scale" and sid in ("major-pentatonic", "minor-pentatonic"):
        if sid == "major-pentatonic":
            return p, (p - 1 - 4) % 5 + 1
        return (p - 1 + 4) % 5 + 1 + 0, p
    return None


def cmd_positions(a):
    pc, kind, sid = parse_key(a.key)
    s = scale_info(kind, sid)
    tuning, off, _ = tuning_for(a.tuning, a.instrument)
    std = TUNINGS[f"{a.instrument}-standard"]
    shape_pc = (pc - a.capo - off) % 12
    semis = [semi(d) % 12 for d in s["degrees"]]
    per = {"3nps": 3, "4nps": 4, "box": 2}[a.system]
    if a.system == "box" and len(semis) != 5:
        sys.exit("box positions are for pentatonic scales")
    if a.system != "box" and len(semis) != 7:
        sys.exit(f"{a.system} positions are for seven-note scales; use --system box for pentatonics")
    tn = tonic_name(shape_pc, kind, sid)
    names = spell_scale(tn, s["degrees"])
    head = f"Concert key {key_label(pc, kind, sid)}"
    if a.capo or off:
        head += f"; capo {a.capo or 'none'}, tuning offset {off:+d} → written key {key_label(shape_pc, kind, sid)}; frets from the capo"
    print(head + "\n")
    char = s.get("characteristic")
    positions = [a.position] if a.position else range(1, len(semis) + 1)
    for p in positions:
        cells = position_cells(std["midi"], shape_pc, semis, p - 1, per)

        def label(i):
            t = s["degrees"][i] if a.labels == "degrees" else names[i]
            if i == 0:
                return f"({t})"
            return t + "*" if char and s["degrees"][i] == char else t

        title = f"{key_label(shape_pc, kind, sid)} · {a.system.upper()} position {p}"
        alt = other_names(kind, sid, p, len(semis), a.system)
        if alt:
            parent = key_tonic((shape_pc + MODES[sid]["parent_major"]) % 12) if kind == "mode" else None
            if kind == "mode" and sid not in ("ionian", "aeolian"):
                rel = next(n for n in spell_scale(parent, MAJOR_DEGREES)
                           if pc_of(n) == (shape_pc + MODES[sid]["relative_minor"]) % 12)
                title += f"\n  = {parent} major position {alt[0]} = {rel} minor position {alt[1]}"
            elif kind == "mode":
                rel_pc = (shape_pc + (9 if sid == "ionian" else 3)) % 12
                other = key_tonic(rel_pc, minor=sid == "ionian")
                title += f"\n  = {other} {'minor' if sid == 'ionian' else 'major'} position {alt[1] if sid == 'ionian' else alt[0]}"
            else:
                rel_pc = (shape_pc + (9 if sid == "major-pentatonic" else 3)) % 12
                other = key_tonic(rel_pc, minor=sid == "major-pentatonic")
                kind_other = "minor" if sid == "major-pentatonic" else "major"
                title += f"\n  = {other} {kind_other} pentatonic box {alt[1] if sid == 'major-pentatonic' else alt[0]}"
        if char:
            title += f"\n  ( ) = tonic   * = {char}, the note to lean on"
        print(render(cells, label, std["names"], title) + "\n")


# ---------------------------------------------------------------------------------------------
# Chords and voicings

SUFFIXES = sorted({(sym, c["id"]) for c in CHORDS for sym in c["symbols"]}, key=lambda x: -len(x[0]))
CHORD_BY_ID = {c["id"]: c for c in CHORDS}


def parse_chord(sym: str):
    """'Bm/A' -> (root pc, root name, chord dict, bass pc or None); None if not a chord."""
    m = re.fullmatch(r"([A-G][#b]?)(.*?)(?:/([A-G][#b]?))?", sym)
    if not m:
        return None
    root, suf, bass = m.groups()
    for s, cid in SUFFIXES:
        if suf == s:
            return pc_of(root), root, CHORD_BY_ID[cid], (pc_of(bass) if bass else None)
    return None


def chord_sets(root, chord):
    req = {(root + semi(d)) % 12 for d in chord["formula"] if d not in chord["optional"]}
    allowed = {(root + semi(d)) % 12 for d in chord["formula"]}
    return req, allowed


def chord_symbol(root_name, chord, bass_name=None):
    return root_name + chord["symbols"][0] + (f"/{bass_name}" if bass_name else "")


def frets_of(text: str):
    parts = text.split("-") if "-" in text else list(text)
    return [None if p.lower() == "x" else int(p) for p in parts]


def frets_text(frets):
    if all(f is None or f < 10 for f in frets):
        return "".join("x" if f is None else str(f) for f in frets)
    return "-".join("x" if f is None else str(f) for f in frets)


def name_notes(midi):
    """Chord names for a set of MIDI notes, best first."""
    pcs = {m % 12 for m in midi}
    bass = min(midi) % 12
    found = []
    for root in pcs:
        for c in CHORDS:
            req, allowed = chord_sets(root, c)
            extra = pcs - allowed
            if not req <= pcs or len(extra) > (0 if root == bass else 1):
                continue
            if extra and (extra != {bass} or c["id"] == "power"):
                continue  # a power chord over a third is a triad, not a slash chord
            missing = len(allowed - pcs)
            slash = root != bass
            if slash and missing:
                continue  # over a foreign bass, the chord itself must be complete
            score = (slash, missing, len(c["formula"]))
            rn = DEFAULT_NAMES[root]
            found.append((score, chord_symbol(rn, c, DEFAULT_NAMES[bass] if slash else None)))
    return [n for _, n in sorted(found)]


def caged_shape(frets):
    """Which CAGED reference shape these frets are, moved by n frets -> (letter, n, chord) or None."""
    for v in VOICINGS:
        if not v.get("caged"):
            continue
        ref = frets_of(v["frets"])
        if [f is None for f in ref] != [f is None for f in frets]:
            continue
        diffs = {f - r for f, r in zip(frets, ref) if f is not None}
        if len(diffs) == 1:
            n = diffs.pop()
            if n == 0 or (0 < n <= 12 and min(f for f in ref if f is not None) == 0):
                return v["caged"], n, v["chord"]
    return None


def chord_box(frets, names):
    played = [f for f in frets if f]
    lo = min(played) if played else 1
    hi = max(played) if played else 4
    if hi <= 4:
        lo = 1
    hi = max(hi, lo + 3)
    out = ["      " + " ".join(n[0] for n in names),
           "      " + " ".join("x" if f is None else ("o" if f == 0 else " ") for f in frets),
           "      " + ("=" if lo == 1 else "-") * (2 * len(frets) - 1)]
    for r in range(lo, hi + 1):
        out.append(f"{r:>3}fr " + " ".join("●" if f == r else "|" for f in frets))
    return "\n".join(out)


def cmd_voicing(a):
    frets = frets_of(a.frets)
    tuning, off, _ = tuning_for(a.tuning)
    std = TUNINGS["guitar-standard"]
    if len(frets) != len(tuning):
        sys.exit(f"{a.frets} has {len(frets)} strings; the tuning has {len(tuning)}")
    midi = [tuning[i] + a.capo + f for i, f in enumerate(frets) if f is not None]
    shape_midi = [std["midi"][i] + f for i, f in enumerate(frets) if f is not None]
    names = name_notes(midi)
    best = parse_chord(names[0]) if names else None
    if best:  # spell the notes in the chord's own key
        notes = " ".join(f"{spell_root(m % 12, best[0], 'b3' in best[2]['formula'])}{m // 12 - 1}" for m in midi)
    else:
        notes = " ".join(f"{DEFAULT_NAMES[m % 12]}{m // 12 - 1}" for m in midi)
    print(f"{frets_text(frets)}: sounds {names[0] if names else '?'}  ({notes})")
    if len(names) > 1:
        print(f"  also reads as: {', '.join(names[1:4])}")
    if a.capo or off:
        sn = name_notes(shape_midi)
        print(f"  shape: {sn[0] if sn else '?'} (as played in standard tuning, frets from the capo)")
    cs = caged_shape(frets)
    if cs:
        print(f"  CAGED: {cs[0]} shape" + (f" moved up {cs[1]} frets (from {cs[2]})" if cs[1] else " (open)"))
    print(chord_box(frets, TUNINGS["guitar-standard"]["names"]))


def cmd_voicings(a):
    parsed = parse_chord(a.chord)
    if not parsed:
        sys.exit(f"can't read chord {a.chord!r}")
    root, root_name, chord, bass = parsed
    rows = {}
    for v in VOICINGS:
        p = parse_chord(v["chord"])
        if p and p[0] == root and p[2]["id"] == chord["id"] and p[3] == bass:
            rows[v["frets"]] = (v.get("caged", ""), "listed" + (f", {v['caged']} shape" if v.get("caged") else "")
                                + (", rare" if v.get("rare") else ""))
    if bass is None:
        for v in VOICINGS:
            p = parse_chord(v["chord"])
            if not v.get("caged") or not p or p[2]["id"] != chord["id"] or p[3] is not None:
                continue
            ref = frets_of(v["frets"])
            if min(f for f in ref if f is not None) != 0:
                continue  # only open reference shapes move as a whole
            n = (root - p[0]) % 12
            moved = [None if f is None else f + n for f in ref]
            if max(f for f in moved if f is not None) > 17:
                continue
            key = frets_text(moved)
            if key not in rows:
                rows[key] = (v["caged"], f"{v['caged']} shape" + (f" at fret {n}" if n else " (open)")
                             + (", rare" if v.get("rare") else ""))
    if not rows:
        print(f"no voicings for {a.chord} in voicings.toml")
        return
    std = TUNINGS["guitar-standard"]
    order = sorted(rows.items(), key=lambda kv: min(f for f in frets_of(kv[0]) if f is not None))
    print(f"{a.chord}:")
    for fr, (shape, how) in order:
        if "rare" in how and not a.all:
            continue
        print(f"  {fr:<18} {how}")
        if a.boxes:
            print(chord_box(frets_of(fr), std["names"]) + "\n")


# ---------------------------------------------------------------------------------------------
# Charts

TOKEN = re.compile(r"\S+")


def chord_line(line: str):
    toks = TOKEN.findall(line)
    if not toks:
        return None
    parsed = [parse_chord(t) for t in toks]
    return [(m.start(), m.group(0), p) for m, p in zip(TOKEN.finditer(line), parsed)] if all(parsed) else None


def read_chart(path: Path):
    text = path.read_text()
    head = " ".join(text.splitlines()[:8])
    key = re.search(r"Key:\s*([A-G][#b]?m?)(?![a-z])", head)
    capo = re.search(r"Capo:\s*(\d+)", head)
    tun = re.search(r"Tuning:\s*((?:[A-G][#b]?\s*){6})", head)
    names = tun.group(1).split() if tun else None
    if names:
        # "E A D G B EKey:" runs into the next field; keep exactly six names
        names = re.findall(r"[A-G][#b]?", tun.group(1))[:6]
    _, off, _ = tuning_for(" ".join(names) if names else None)
    return {"text": text, "key": key.group(1) if key else None,
            "capo": int(capo.group(1)) if capo else 0, "offset": off, "tuning": names}


def spell_root(pc, key_pc, minor):
    tonic = key_tonic(key_pc, minor)
    scale = spell_scale(tonic, MODES["aeolian" if minor else "ionian"]["degrees"])
    for n in scale:
        if pc_of(n) == pc:
            return n
    sig = next(k["accidentals"] for k in KEYS if k["minor" if minor else "major"] == tonic)
    sharp = DEFAULT_NAMES[pc].replace("Eb", "D#").replace("Ab", "G#").replace("Bb", "A#")
    flat = DEFAULT_NAMES[pc].replace("C#", "Db").replace("F#", "Gb")
    return sharp if sig > 0 else flat


def transpose_symbol(sym, n, key_pc, minor):
    root, root_name, chord, bass = parse_chord(sym)
    suffix = sym[len(root_name):].split("/")[0]
    out = spell_root((root + n) % 12, key_pc, minor) + suffix
    if bass is not None:
        out += "/" + spell_root((bass + n) % 12, key_pc, minor)
    return out


def transpose_text(text, n, key_pc, minor):
    out = []
    for line in text.splitlines():
        toks = chord_line(line)
        if not toks:
            out.append(line)
            continue
        new, col = "", 0
        for start, tok, _ in toks:
            pos = max(start, len(new) + (1 if new else 0))
            new += " " * (pos - len(new)) + transpose_symbol(tok, n, key_pc, minor)
        out.append(new)
    return "\n".join(out) + "\n"


def cmd_chart_transpose(a):
    c = read_chart(a.chart)
    if not c["key"]:
        sys.exit("the chart has no 'Key:' line; add the concert key first")
    k_pc, k_minor = pc_of(c["key"].rstrip("m")), c["key"].endswith("m")
    old_shift = c["capo"] + c["offset"]
    if a.semitones is not None:
        n = a.semitones
        new_capo, new_off, new_names = c["capo"], c["offset"], c["tuning"]
    else:
        tuning, new_off, _ = tuning_for(a.to_tuning) if a.to_tuning else (None, c["offset"], "")
        new_capo = a.to_capo if a.to_capo is not None else c["capo"]
        n = old_shift - (new_capo + new_off)
        new_names = a.to_tuning.split() if a.to_tuning and a.to_tuning not in TUNINGS else (
            TUNINGS[a.to_tuning]["names"] if a.to_tuning else c["tuning"])
    sounding = k_pc if a.semitones is None else (k_pc + n) % 12
    shape_pc = (sounding - new_capo - new_off) % 12
    body = "\n".join(l for l in c["text"].splitlines() if not re.match(r"\s*(Tuning|Key|Capo|Written key|Shape key|Source|Voicings|Strumming):", l))
    sk = key_tonic(shape_pc, k_minor) + ("m" if k_minor else "")
    head = [f"Tuning: {' '.join(new_names) if new_names else 'E A D G B E'}",
            f"Key: {key_tonic(sounding, k_minor)}{'m' if k_minor else ''}",
            f"Capo: {new_capo if new_capo else 'none'}",
            f"Written key: {sk} (chords below are shapes; transposed {n:+d} from {a.chart.name})"]
    result = "\n".join(head) + "\n\n" + transpose_text(body.lstrip("\n"), n, shape_pc, k_minor)
    if a.out:
        with a.out.open("x") as f:
            f.write(result)
        print(f"wrote {a.out}")
    else:
        print(result)


def chart_line_starts(c):
    """Indexes into chart_sequence(c) of the first chord on each chord line."""
    idx, out = 0, []
    for line in c["text"].splitlines():
        toks = chord_line(line)
        if toks and not re.match(r"\s*(Tuning|Key|Capo)", line):
            out.append(idx)
            idx += len(toks)
    return out


def phrase_starts(inferred, nd):
    """Indexes of inferred chords that start a section or a 4-bar phrase within it."""
    first, out, prev = {}, [], None
    for bi, (_, _, sec) in enumerate(nd["bars"]):
        if sec != prev or bi == 0:
            first_bar = bi
            prev = sec
        first[bi] = first_bar
    for i, (bi, start, *_r) in enumerate(inferred):
        if abs(start - nd["bars"][bi][0]) < 1e-6 and (bi - first[bi]) % 4 == 0:
            out.append(i)
    return out


def chart_sequence(c):
    """Chord sequence as sounding (root pc, chord id, bass pc)."""
    shift = c["capo"] + c["offset"]
    seq = []
    for line in c["text"].splitlines():
        toks = chord_line(line)
        if toks and not re.match(r"\s*(Tuning|Key|Capo)", line):
            for _, tok, (root, _, chord, bass) in toks:
                seq.append(((root + shift) % 12, chord["id"], None if bass is None else (bass + shift) % 12, tok))
    return seq


def cmd_chart_compare(a):
    charts = [(p, read_chart(p)) for p in a.charts]
    base_p, base = charts[0]
    base_seq = chart_sequence(base)
    for p, c in charts:
        seq = chart_sequence(c)
        shift = c["capo"] + c["offset"]
        print(f"{p.name}: capo {c['capo'] or 'none'}, tuning offset {c['offset']:+d}, header key {c['key']}, "
              f"{len(seq)} chords")
    print()
    import difflib
    for p, c in charts[1:]:
        seq = chart_sequence(c)
        sm = difflib.SequenceMatcher(a=[x[:3] for x in base_seq], b=[x[:3] for x in seq], autojunk=False)
        print(f"{base_p.name} vs {p.name}: {sm.ratio():.0%} of the sounding chords match")
        shown = 0
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal":
                continue
            left = " ".join(x[3] for x in base_seq[i1:i2]) or "—"
            right = " ".join(x[3] for x in seq[j1:j2]) or "—"
            print(f"   {op} at chord {i1 + 1}: {left}  |  {right}")
            shown += 1
            if shown >= 8:
                print("   …")
                break


# ---------------------------------------------------------------------------------------------
# Key estimation

KK_MAJOR = [6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]
KK_MINOR = [6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]


def _corr(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    num = sum((a - mx) * (b - my) for a, b in zip(x, y))
    den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
    return num / den if den else 0


def estimate(hist: Counter, tonic_votes: Counter, source: str, header_key=None):
    total = sum(hist.values()) or 1
    vec = [hist.get(i, 0) for i in range(12)]
    ks = []
    for t in range(12):
        rot = vec[t:] + vec[:t]
        ks.append((_corr(rot, KK_MAJOR), t, False))
        ks.append((_corr(rot, KK_MINOR), t, True))
    ks.sort(reverse=True)
    print(f"Source: {source}")
    print("Pitch classes: " + " ".join(f"{DEFAULT_NAMES[k]} {v / total:.0%}" for k, v in hist.most_common()))
    print("Key profile fit (Krumhansl–Kessler): " + ", ".join(
        f"{key_tonic(t, m)}{' minor' if m else ' major'} {r:.2f}" for r, t, m in ks[:4]))
    # the seven-note collection that holds the most of the music
    fits = []
    for p in range(12):
        dia = {(p + semi(d)) % 12 for d in MAJOR_DEGREES}
        fits.append((sum(hist.get(i, 0) for i in dia) / total, p, dia))
    fits.sort(reverse=True)
    cover, parent, dia = fits[0]
    outside = [(DEFAULT_NAMES[i], hist[i] / total) for i in sorted(hist, key=hist.get, reverse=True) if i not in dia and hist[i]]
    print(f"Best-fitting parent scale: {key_tonic(parent)} major = {key_tonic((parent + 9) % 12, True)} minor "
          f"({cover:.0%} of the notes)")
    if outside:
        print("Notes outside it: " + ", ".join(f"{n} {s:.0%}" for n, s in outside)
              + "  (borrowed chords or a key change: see docs/theory/key-analysis.md)")
    votes = [(v, t) for t, v in tonic_votes.items() if t in dia]
    votes.sort(reverse=True)
    if votes:
        tvs = sum(v for v, _ in votes) or 1
        print("Tonic evidence (bass, first and last chords): " + ", ".join(
            f"{spell_root(t, parent, False)} {v / tvs:.0%}" for v, t in votes[:3]))
        # Major or relative minor is the default reading; a modal tonic has to win clearly
        # (half as many votes again as either), since bass lines lean on IV and vi too.
        vd = dict((t, v) for v, t in votes)
        home = max((parent, (parent + 9) % 12), key=lambda t: (vd.get(t, 0), t == parent))
        t = votes[0][1]
        if t not in (parent, (parent + 9) % 12) and votes[0][0] < 1.5 * vd.get(home, 0):
            print(f"  ({spell_root(t, parent, False)} leads the votes but not clearly; reading it as major/minor)")
            t = home
        mode = next(m for m in MODES.values() if (t + m["parent_major"]) % 12 == parent)
        print(f"Likely: {key_label(t, 'mode', mode['id'])} (notation view); advice: think "
              f"{key_tonic(parent)} major / {key_tonic((parent + 9) % 12, True)} minor shapes")
    if header_key:
        print(f"The chart's own Key line says: {header_key}")


# Sources for the song key, best first (docs/theory/key-analysis.md, "Sources"):
#   1 a chord chart (.md)  2 chords inferred from a GP or MIDI file  3 note weights (last resort)

INFER_QUALITIES = ["major", "minor", "power", "diminished", "sus4", "sus2",
                   "dominant-7", "minor-7", "major-7", "half-diminished"]


def load_notes(path):
    """Timed notes from a GP or MIDI file: {"tracks", "bars", "notes"} as gp_read.events()."""
    suf = path.suffix.lower()
    if suf in GP_SUFFIXES:
        sys.path.insert(0, str(ROOT / "scripts"))
        import gp_read
        return gp_read.events_file(path)
    import mido
    mid = mido.MidiFile(str(path))
    tpb = mid.ticks_per_beat
    tracks, notes, sigs, last, markers = {}, [], [(0, 4, 4)], 0, []
    names = {}
    for ti, track in enumerate(mid.tracks):
        t, on, prog = 0, {}, {}
        for msg in track:
            t += msg.time
            if msg.type == "track_name":
                names[ti] = msg.name
            elif msg.type == "marker":
                markers.append((t, msg.text.strip()))
            elif msg.type == "time_signature":
                sigs.append((t, msg.numerator, msg.denominator))
            elif msg.type == "program_change":
                prog[msg.channel] = msg.program
            elif msg.type in ("note_on", "note_off") and msg.channel != 9:
                key = (msg.channel, msg.note)
                if msg.type == "note_on" and msg.velocity > 0:
                    on[key] = t
                elif key in on:
                    s = on.pop(key)
                    k = (ti, msg.channel)
                    if k not in tracks:
                        tracks[k] = {"name": f"{names.get(ti, f'track {ti}')} ch{msg.channel + 1}",
                                     "tuning": [0], "capo": 0, "bass": False, "_pitches": [],
                                     "_prog": prog.get(msg.channel)}
                    tracks[k]["_pitches"].append(msg.note)
                    notes.append((k, s / tpb, (t - s) / tpb, msg.note))
        last = max(last, t)
    order = list(tracks)
    for k, tr in tracks.items():
        p = sorted(tr.pop("_pitches"))
        prog = tr.pop("_prog")
        tr["bass"] = "bass" in tr["name"].lower() or (prog is not None and 32 <= prog <= 39) or p[len(p) // 2] < 43
        tr["keys"] = (any(k in tr["name"].lower() for k in ("piano", "keys", "keyboard", "organ", "rhodes", "synth"))
                      or (prog is not None and prog <= 23 and not tr["bass"]))
    notes = [(order.index(k), s, d, m) for k, s, d, m in notes]
    if any(t == 0 for t, _, _ in sigs[1:]):  # the file's own signature at tick 0 replaces the 4/4 default
        sigs = sigs[1:]
    sigs = sorted(set(sigs))
    bars, pos, end = [], 0.0, last / tpb
    while pos < end:
        num, den = next((n, d) for tt, n, d in reversed(sigs) if tt / tpb <= pos + 1e-6)
        length = num * 4 / den
        sec = next((n for tt, n in reversed(sorted(markers)) if tt / tpb <= pos + 1e-6), None)
        bars.append((pos, length, sec))
        pos += length
    return {"tracks": [tracks[k] for k in order], "bars": bars, "notes": notes}


def infer_chords(nd):
    """Chords from timed notes: each bar in halves (4/4 and longer) or whole, the best-fitting
    chord from the notes sounding in it; same chord in both halves merges. Returns a list of
    (bar index, start, dur, root, chord id, bass pc, symbol)."""
    bass_tracks = {i for i, t in enumerate(nd["tracks"]) if t["bass"]}
    # melody lines (lead, solo, vocals) add passing notes: they count less than the rhythm parts
    melody = {i for i, t in enumerate(nd["tracks"])
              if re.search(r"lead|solo|vocal|voice|melody|harmon|v\. ", t["name"], re.I)}
    out = []
    for bi, (start, length, _) in enumerate(nd["bars"]):
        cuts = [start, start + length / 2, start + length] if length >= 4 else [start, start + length]
        for a, b in zip(cuts, cuts[1:]):
            w, bass_at, low = Counter(), None, None
            for ti, s, d, m in nd["notes"]:
                ov = min(b, s + d) - max(a, s)
                if ov <= 0:
                    continue
                if s < a - 1e-6:  # still ringing from before: counts less than a note struck here
                    ov *= 0.3
                if ti in melody:
                    ov *= 0.3
                w[m % 12] += ov
                if ti in bass_tracks and s <= a + 0.25 and (bass_at is None or m < bass_at):
                    bass_at = m
                if low is None or m < low[0] or (m == low[0]):
                    low = (m, ov) if low is None or m < low[0] else low
            if not w:
                continue
            bass_pc = (bass_at if bass_at is not None else low[0]) % 12
            total = sum(w.values())
            best = None
            for r in range(12):
                for cid in INFER_QUALITIES:
                    c = CHORD_BY_ID[cid]
                    tones = {(r + semi(d)) % 12 for d in c["formula"]}
                    req = {(r + semi(d)) % 12 for d in c["formula"] if d not in c["optional"]}
                    covered = sum(w[p] for p in tones) / total
                    missing = sum(1 for p in req if w[p] / total < 0.03)
                    score = (2 * covered - 1 - 0.15 * missing - 0.04 * len(tones)
                             + (0.15 if r == bass_pc else 0))
                    if best is None or score > best[0]:
                        best = (score, r, cid)
            _, r, cid = best
            bass = None if bass_pc == r else bass_pc
            if out and out[-1][0] == bi and out[-1][3:6] == (r, cid, bass):
                o = out[-1]
                out[-1] = (o[0], o[1], o[2] + (b - a), r, cid, bass, o[6])
                continue
            sym = chord_symbol(DEFAULT_NAMES[r], CHORD_BY_ID[cid], DEFAULT_NAMES[bass] if bass is not None else None)
            out.append((bi, a, b - a, r, cid, bass, sym))
    return out


def print_inferred(seq, nd, per_line=4):
    rows, cur_sec, line = [], object(), []
    by_bar = {}
    for bi, *_rest, sym in seq:
        by_bar.setdefault(bi, []).append(sym)
    for bi, (_, _, sec) in enumerate(nd["bars"]):
        if sec != cur_sec:
            if line:
                rows.append(line)
                line = []
            if sec:
                rows.append(f"[{sec}]")
            cur_sec = sec
        line.append((bi + 1, " ".join(by_bar.get(bi, ["-"]))))
        if len(line) == per_line:
            rows.append(line)
            line = []
    if line:
        rows.append(line)
    for r in rows:
        if isinstance(r, str):
            print(r)
        else:
            print(f"  {r[0][0]:>3}  | " + " | ".join(f"{s:<9}" for _, s in r) + " |")


def chord_evidence(seq, dia=None, starts=()):
    """Pitch-class weights and tonic votes from a chord sequence of (root, chord id, bass, dur).
    Votes: the bass of each chord by duration, the first and last chord, and V(7)–I moves (capped
    at 15% of the votes, since I–IV reads as V–I too). With dia (a scale's pitch classes), only
    chords that fit the scale vote: a borrowed chord doesn't pull home towards itself."""
    hist, votes = Counter(), Counter()
    total = sum(d for *_, d in seq) or 1
    fits = lambda r, cid: dia is None or {(r + semi(x)) % 12 for x in CHORD_BY_ID[cid]["formula"]} <= dia
    for root, cid, bass, d in seq:
        for deg in CHORD_BY_ID[cid]["formula"]:
            hist[(root + semi(deg)) % 12] += d
        hist[root] += d
        if fits(root, cid):
            votes[bass if bass is not None else root] += d
    for r, cid, _, _ in (seq[0], seq[-1]):
        if fits(r, cid):
            votes[r] += 0.05 * total
    mean = total / len(seq)
    for i in starts:  # the chord that starts a phrase: the ear hears it as a point of arrival
        r, cid, bass, _ = seq[i]
        if fits(r, cid):
            votes[bass if bass is not None else r] += 2 * mean
    cadences = Counter()
    for (r1, c1, _, _), (r2, c2, _, _) in zip(seq, seq[1:]):
        if (r1 - r2) % 12 == 7 and c1 in ("major", "dominant-7", "power") and fits(r2, c2):
            cadences[r2] += 1
    n, vsum = sum(cadences.values()), sum(votes.values())
    for t, k in cadences.items():  # each move counts 2% of the song, all together at most 15%
        votes[t] += min(0.02 * total * n, 0.15 * vsum) * k / n
    return hist, votes, cadences


def best_parent(hist):
    total = sum(hist.values()) or 1
    return max(((sum(hist.get(i, 0) for i in {(p + semi(d)) % 12 for d in MAJOR_DEGREES}) / total, p)
                for p in range(12)))[1]


def dia_of(parent):
    return {(parent + semi(d)) % 12 for d in MAJOR_DEGREES}


def cmd_key(a):
    path = a.file
    suf = path.suffix.lower()
    if suf == ".md":
        c = read_chart(path)
        seq = chart_sequence(c)
        if not seq:
            sys.exit("no chord lines found in the chart")
        chords = [(r, cid, bass, 1) for r, cid, bass, _ in seq]
        hist, _, _ = chord_evidence(chords)
        _, votes, cad = chord_evidence(chords, dia_of(best_parent(hist)), chart_line_starts(c))
        src = f"chord chart {path.name} ({len(seq)} chords, sounding) — source 1, best"
        header = c["key"]
    elif suf in GP_SUFFIXES + (".mid", ".midi"):
        nd = load_notes(path)
        if not nd["notes"]:
            sys.exit("no pitched notes found")
        inferred = infer_chords(nd)
        if a.notes or not inferred:
            hist, votes = Counter(), Counter()
            for ti, s, d, m in nd["notes"]:
                hist[m % 12] += d
                if nd["tracks"][ti]["bass"]:
                    votes[m % 12] += d
            if not votes:
                votes.update(hist)
            estimate(hist, votes, f"note weights in {path.name} — source 3, last resort")
            return
        print(f"Chords inferred from {path.name} (half bars; check by ear before trusting one chord):")
        print_inferred(inferred, nd)
        print()
        chords = [(r, cid, bass, dur) for _, _, dur, r, cid, bass, _ in inferred]
        hist, _, _ = chord_evidence(chords)
        src = f"chords inferred from {path.name} — source 2"
        # The bass, or a piano or keys part, is the clearest read of the scale (Tim, 2026-12-04).
        clean = [t for t in nd["tracks"] if t.get("bass") or t.get("keys")]
        part_hist = Counter()
        for ti, s_, d, m in nd["notes"]:
            if nd["tracks"][ti].get("bass") or nd["tracks"][ti].get("keys"):
                part_hist[m % 12] += d
        ptotal = sum(part_hist.values()) or 1
        if sum(1 for v in part_hist.values() if v / ptotal >= 0.03) >= 5:
            hist = part_hist
            src = (f"{path.name} — source 2: scale from {', '.join(t['name'] for t in clean)}; "
                   "home from the chords inferred over all tracks")
        elif clean:
            src += f" (the {', '.join(t['name'] for t in clean)} part uses too few notes to fix the scale)"
        _, votes, cad = chord_evidence(chords, dia_of(best_parent(hist)), phrase_starts(inferred, nd))
        header = None
        if suf in GP_SUFFIXES:
            sys.path.insert(0, str(ROOT / "scripts"))
            import gp_read
            g = gp_read.collect_file(path)
            ks = g["key_signatures"].most_common(1)[0][0]
            header = f"GP key signature {ks[0]:+d} accidentals, {ks[1]} (often left at the default)"
    else:
        sys.exit("give a chart (.md), Guitar Pro file (.gp, .gpx, .gp3–.gp5) or MIDI file (.mid)")
    if cad:
        print("V–I resolutions onto: " + ", ".join(f"{DEFAULT_NAMES[t]} ×{n}" for t, n in cad.most_common(4)))
    estimate(hist, votes, src, header)


# ---------------------------------------------------------------------------------------------
# Parts: a track's own centre and mode, section by section (docs/theory/key-analysis.md, Levels)

PENT_MAJOR = {0, 2, 4, 7, 9}
DEGREE_NAMES = ["1", "b2", "2", "b3", "3", "4", "#4", "5", "b6", "6", "b7", "7"]
ROMAN = {0: "I", 2: "II", 4: "III", 5: "IV", 7: "V", 9: "VI", 11: "VII", 1: "bII", 3: "bIII",
         6: "#IV", 8: "bVI", 10: "bVII"}


def song_key_from(path):
    """The song key as `key` reads it, without printing: (tonic pc, mode id)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cmd_key(argparse.Namespace(file=path, notes=False))
    m = re.search(r"^Likely: (.+?) \(notation view\)", buf.getvalue(), re.M)
    return parse_key(m.group(1))[::2] if m else None


def landing(notes, bar_len):
    """Where a part lands: duration, plus notes on a bar or half-bar beat, plus phrase ends."""
    w = Counter()
    ordered = sorted(notes)
    for i, (s, d, m) in enumerate(ordered):
        w[m % 12] += d
        if abs((s / (bar_len / 2)) - round(s / (bar_len / 2))) < 1e-3:
            w[m % 12] += d
        nxt = ordered[i + 1][0] if i + 1 < len(ordered) else None
        if nxt is None or nxt - (s + d) >= 1:
            w[m % 12] += max(d, 1)
    return w


def part_report(name, notes, bar_len, chords_at, song, centre, backing, in_key=False):
    """A part read against the section centre. notes: [(start, dur, midi)]; chords_at(t) -> chord
    pcs; song: (pc, mode id); centre: the section's centre pc; backing: Counter of the other
    parts' pitch classes, to settle degrees this part never plays."""
    hist = Counter()
    for s, d, m in notes:
        hist[m % 12] += d
    total = sum(hist.values())
    if not total:
        return None
    used = {p for p, v in hist.items() if v / total >= 0.03}
    c = centre
    btotal = sum(backing.values()) or 1
    bused = {p for p, v in backing.items() if v / btotal >= 0.03}
    deg = lambda p: DEGREE_NAMES[(p - c) % 12]
    out = [f"  {name}"]
    out.append("    notes: " + " ".join(f"{DEFAULT_NAMES[p]} ({deg(p)}) {hist[p] / total:.0%}"
                                        for p in sorted(hist, key=hist.get, reverse=True) if hist[p] / total >= 0.01))
    lands = landing(notes, bar_len)
    top = [p for p in sorted(lands, key=lands.get, reverse=True) if p in used][:2]
    out.append("    lands on: " + ", ".join(f"{DEFAULT_NAMES[p]} (the {deg(p)})" for p in top))
    for r in range(12):
        if {(r + x) % 12 for x in PENT_MAJOR} == used:
            out.append(f"    shape: exactly {key_tonic(r)} major / {key_tonic((r + 9) % 12, True)} minor pentatonic")
    parents = [p for p in range(12) if used <= dia_of(p) and c in dia_of(p)]
    note = ""
    song_parent = (song[0] + MODES[song[1]]["parent_major"]) % 12 if song else None
    if len(parents) > 1 and in_key and song_parent in parents:  # the section is in the song key
        open_ = [p for p in dia_of(song_parent) if any(p not in dia_of(q) for q in parents)]
        note = (" (the part never plays its " + ", ".join(deg(p) for p in sorted(open_, key=lambda p: (p - c) % 12))
                + "; read in the song key)")
        parents = [song_parent]
    if len(parents) > 1:  # the part leaves a degree open: let the backing settle it
        settled = [p for p in parents if (used | bused) <= dia_of(p)]
        if len(settled) == 1:
            extra = sorted(((bused - used) & dia_of(settled[0])), key=lambda p: (p - c) % 12)
            open_ = [p for p in extra if any(p not in dia_of(q) for q in parents)]
            note = (" (the part never plays its " + ", ".join(deg(p) for p in open_)
                    + "; the backing does: " + ", ".join(DEFAULT_NAMES[p] for p in open_) + ")")
            parents = settled
    mode_of = lambda p: next(m for m in MODES.values() if (c + m["parent_major"]) % 12 == p)
    where = f" ({ROMAN[(c - song[0]) % 12]} of {key_label(song[0], 'mode', song[1])})" if song else ""
    if not parents:
        out.append(f"    mode over {DEFAULT_NAMES[c]}{where}: doesn't fit one major scale (chromatic or a key change)")
    elif len(parents) == 1:
        m = mode_of(parents[0])
        out.append(f"    mode over {DEFAULT_NAMES[c]}{where}: {key_label(c, 'mode', m['id'])}{note}; "
                   f"advice: {key_tonic(parents[0])} major / {key_tonic((parents[0] + 9) % 12, True)} minor shapes")
    else:
        sets = [{(x - c) % 12 for x in dia_of(p)} for p in parents]
        missing = [DEGREE_NAMES[r] for r in sorted(set().union(*sets) - set.intersection(*sets))]
        if len(missing) > 3:
            out.append(f"    mode over {DEFAULT_NAMES[c]}{where}: too few notes to name one "
                       f"({' '.join(DEFAULT_NAMES[p] for p in sorted(used, key=lambda p: (p - c) % 12))})")
            ct = sum(d for s, d, m in notes if (ch := chords_at(s)) and m % 12 in ch) / total
            out.append(f"    on chord tones: {ct:.0%} of the time")
            return "\n".join(out)
        out.append(f"    mode over {DEFAULT_NAMES[c]}{where}: "
                   + " or ".join(key_label(c, "mode", mode_of(p)["id"]) for p in parents[:3])
                   + f" (open: {', '.join(missing)})")
    ct = sum(d for s, d, m in notes if (ch := chords_at(s)) and m % 12 in ch) / total
    out.append(f"    on chord tones: {ct:.0%} of the time")
    return "\n".join(out)


def song_doc_key(folder):
    """The `key:` in the song doc's frontmatter (type: song) in this folder, if any."""
    for md in sorted(folder.glob("*.md")):
        head = md.read_text().split("\n---", 1)[0]
        if re.search(r"^type:\s*song\b", head, re.M):
            m = re.search(r"^key:\s*([A-G][#b♯♭]?(?:m|\s+minor|\s+major)?)\b", head, re.M)
            if m:
                return m.group(1).replace("♯", "#").replace("♭", "b")
    return None


def section_centre(sec_notes, sec_chords, starts, song, nd, bar_len):
    """A section's centre, read against the song key first (key-analysis.md, Levels).
    Returns (centre pc, description, in the song key?)."""
    hist = Counter()
    for _, s, d, m in sec_notes:
        hist[m % 12] += d
    total = sum(hist.values())
    if not total or not sec_chords:
        return None, "", False
    used = {p for p, v in hist.items() if v / total >= 0.03}
    # where phrases start (the section's first bar and every 4 bars after)
    ps = Counter()
    for i, x in sec_chords:
        if i in starts:
            ps[(x[3], CHORD_BY_ID[x[4]]["formula"][1] if len(CHORD_BY_ID[x[4]]["formula"]) > 1 else "")] += 1
    minor_root = lambda r: any(rr == r and f == "b3" for (rr, f) in ps)
    roots = Counter()
    for (r, _), n in ps.items():
        roots[r] += n
    if not song:
        r = max(roots, key=roots.get) if roots else sec_chords[0][1][3]
        return r, f"centre {DEFAULT_NAMES[r]} (phrases start there)", False
    sp = (song[0] + MODES[song[1]]["parent_major"]) % 12
    rel = (sp + 9) % 12
    if used <= dia_of(sp):
        top = max(roots, key=roots.get) if roots else song[0]
        if (top != song[0] and top in (sp, rel) and roots[top] >= 2
                and roots[top] >= 2 * roots.get(song[0], 0)):  # a clear majority, not one bar
            label = key_label(top, "mode", "aeolian" if top == rel else "ionian")
            return top, (f"in the song key's notes, centred on {label} (phrases start on "
                         f"{DEFAULT_NAMES[top]}{'m' if minor_root(top) else ''})"), True
        return song[0], f"in the song key, {key_label(song[0], 'mode', song[1])}", True
    # the section leaves the song key: find its scale, then its centre from the phrase starts
    best = max((p for p in range(12) if p != sp),
               key=lambda p: sum(v for q, v in hist.items() if q in dia_of(p)))
    outside = sorted(used - dia_of(sp), key=lambda q: (q - song[0]) % 12)
    cand = {r: n for r, n in roots.items() if r in dia_of(best)}
    if cand:
        top = max(cand, key=cand.get)
        why = f"phrases start on {DEFAULT_NAMES[top]}{'m' if minor_root(top) else ''}"
    else:
        lw = landing([(s, d, m) for t_, s, d, m in sec_notes if nd["tracks"][t_]["bass"]] or
                     [(s, d, m) for t_, s, d, m in sec_notes], bar_len)
        top = max((q for q in lw if q in dia_of(best)), key=lw.get, default=song[0])
        why = "where the bass lands"
    out_names = " ".join(DEFAULT_NAMES[q] for q in outside)
    if top == song[0]:
        return top, (f"home stays {key_label(song[0], 'mode', song[1])}, with {out_names} from outside it "
                     f"(a borrowed chord, or a short stop elsewhere: see key-analysis); {why}"), False
    return top, (f"leaves the song key ({out_names} not in "
                 f"{key_label(song[0], 'mode', song[1])}); centre {DEFAULT_NAMES[top]}, {why}"), False


def cmd_part(a):
    nd = load_notes(a.file)
    doc_key = song_doc_key(a.file.parent)
    if a.key:
        song, how_key = parse_key(a.key)[::2], "given"
    elif doc_key:
        song, how_key = parse_key(doc_key)[::2], "the song doc"
    else:
        song, how_key = song_key_from(a.file), "read with `key`"
    print(f"Song key: {key_label(song[0], 'mode', song[1])} ({how_key})" if song else "Song key: ?")
    inferred = infer_chords(nd)
    starts = set(phrase_starts(inferred, nd))
    spans = [(s, s + d, {(r + semi(x)) % 12 for x in CHORD_BY_ID[cid]["formula"]}) for _, s, d, r, cid, _, _ in inferred]

    def chords_at(t):
        for s, e, pcs in spans:
            if s <= t < e:
                return pcs
        return None

    want = [i for i, t in enumerate(nd["tracks"])
            if t["tuning"] is not None and (not a.track or a.track.lower() in t["name"].lower())]
    if not want:
        sys.exit("no matching pitched track; tracks: " + ", ".join(t["name"] for t in nd["tracks"]))
    # group bars into sections (or the whole song)
    secs = []
    for bi, (s, length, sec) in enumerate(nd["bars"]):
        label = sec or "Song"
        if not secs or secs[-1][0] != label:
            secs.append([label, bi, bi, s, s + length])
        else:
            secs[-1][2], secs[-1][4] = bi, s + length
    if a.section:
        secs = [x for x in secs if a.section.lower() in x[0].lower()]
    bar_len = nd["bars"][0][1] if nd["bars"] else 4
    for label, b1, b2, s0, s1 in secs:
        sec_notes = [(t_, s, d, m) for t_, s, d, m in nd["notes"] if s0 <= s < s1]
        sec_chords = [(i, x) for i, x in enumerate(inferred) if s0 <= x[1] < s1]
        centre, how, in_key = section_centre(sec_notes, sec_chords, starts, song, nd, bar_len)
        if centre is None:
            continue
        block = []
        for ti in want:
            ns = [(s, d, m) for t_, s, d, m in sec_notes if t_ == ti]
            if len(ns) >= 4:
                backing = Counter()
                for t_, s, d, m in sec_notes:
                    if t_ != ti:
                        backing[m % 12] += d
                r = part_report(nd["tracks"][ti]["name"], ns, bar_len, chords_at, song, centre, backing,
                                in_key)
                if r:
                    block.append(r)
        if block:
            print(f"\n[{label}] bars {b1 + 1}–{b2 + 1}: {how}")
            print("\n".join(block))


# ---------------------------------------------------------------------------------------------
# Sources: where a song's chart, GP and MIDI files agree or disagree, song and section

FAMILY = {"major": "", "6": "", "add9": "", "major-7": "", "dominant-7": "", "dominant-9": "",
          "major-9": "", "minor": "m", "minor-7": "m", "minor-6": "m", "minor-add9": "m",
          "minor-9": "m", "diminished": "dim", "half-diminished": "dim", "diminished-7": "dim",
          "augmented": "aug", "power": "5", "sus2": "sus", "sus4": "sus", "7sus4": "sus"}
OPEN_FAMILIES = {"5", "sus"}  # no third: matches a major or minor chord on the same root
SECTION_ALIASES = {"coda": "outro", "outroriff": "outro", "outrosolo": "outro", "prechorus": "prechorus"}


def norm_section(name):
    n = re.sub(r"[^a-z]", "", (name or "song").lower())
    return SECTION_ALIASES.get(n, n)


def chart_sections(c):
    """[(name, [(root, chord id, bass, dur)])] from a chart's [Section] headers, sounding pitch."""
    shift = c["capo"] + c["offset"]
    out, cur = [], None
    for line in c["text"].splitlines():
        h = re.match(r"\s*\[(.+?)\]\s*$", line)
        if h:
            cur = (h.group(1).strip(), [])
            out.append(cur)
            continue
        toks = chord_line(line)
        if toks and cur and not re.match(r"\s*(Tuning|Key|Capo|Voicings)", line):
            for _, _, (root, _, chord, bass) in toks:
                cur[1].append(((root + shift) % 12, chord["id"], None if bass is None else (bass + shift) % 12, 1))
    return [s for s in out if s[1]]


def file_sections(nd, inferred):
    out = []
    for bi, (start, length, sec) in enumerate(nd["bars"]):
        if not out or out[-1][0] != (sec or "Song"):
            out.append((sec or "Song", []))
        out[-1][1].extend((r, cid, bass, dur) for b, _, dur, r, cid, bass, _ in inferred if b == bi)
    return [s for s in out if s[1]]


def section_summary(chords, song_dia):
    """Simplified chords in order of first appearance, chord-tone scale, notes outside the song key."""
    seen, syms = set(), []
    hist = Counter()
    for r, cid, bass, d in chords:
        fam = FAMILY.get(cid, "")
        sym = DEFAULT_NAMES[r] + fam
        if sym not in seen:
            seen.add(sym)
            syms.append(sym)
        for x in CHORD_BY_ID[cid]["formula"]:
            hist[(r + semi(x)) % 12] += d
    total = sum(hist.values()) or 1
    outside = sorted(p for p, v in hist.items() if v / total >= 0.02 and p not in song_dia)
    first = DEFAULT_NAMES[chords[0][0]] + FAMILY.get(chords[0][1], "")
    present = {p for p, v in hist.items() if v / total >= 0.01}
    return {"chords": syms, "first": first, "outside": outside, "present": present,
            "set": {(r, FAMILY.get(cid, "")) for r, cid, _, _ in chords}}


def chords_agree(a, b):
    """Share of chords two sections have in common; a power or sus chord matches any family."""
    def has(s, item):
        r, f = item
        return any(r == r2 and (f == f2 or {f, f2} & OPEN_FAMILIES) for r2, f2 in s)
    common = sum(1 for x in a if has(b, x))
    only_a = [x for x in a if not has(b, x)]
    only_b = [x for x in b if not has(a, x)]
    total = common + len(only_b)
    return (common / total if total else 1.0), only_a, only_b


def sym_of(item):
    r, f = item
    return DEFAULT_NAMES[r] + f


def cmd_sources(a):
    paths = []
    for p in a.paths:
        if p.is_dir():
            paths += sorted(x for x in p.iterdir() if x.suffix.lower() == ".md" and "chord" in x.name.lower())
            paths += sorted(x for x in p.iterdir() if x.suffix.lower() in GP_SUFFIXES)
            paths += sorted(x for x in p.iterdir() if x.suffix.lower() in (".mid", ".midi"))
        else:
            paths.append(p)
    if not paths:
        sys.exit("no chart (*chord*.md), GP or MIDI files found")
    sources = []
    for p in paths:
        if p.suffix.lower() == ".md":
            c = read_chart(p)
            secs, kind, rank = chart_sections(c), "chart", 1
            if not secs:
                secs = [("Song", [(r, cid, b, 1) for r, cid, b, _ in chart_sequence(c)])]
        else:
            nd = load_notes(p)
            secs, kind, rank = file_sections(nd, infer_chords(nd)), "GP" if p.suffix.lower() != ".mid" else "MIDI", 2
        read = song_key_from(p)
        key = read
        if kind == "chart" and c["key"]:  # a chart's Key line is the document naming its key
            key = parse_key(c["key"])[::2]
        sources.append({"path": p, "kind": kind, "rank": rank, "secs": secs, "key": key, "read": read})
    sources.sort(key=lambda s: s["rank"])

    print("Song key, by source (best source first):")
    for s in sources:
        k = s["key"]
        extra = ""
        if s["read"] != k:
            r = s["read"]
            extra = (f" (its Key line); its chords read {key_label(r[0], 'mode', r[1]) if r else '?'}"
                     " — check with key-analysis")
        print(f"  {s['kind']:<5} {s['path'].name}: {key_label(k[0], 'mode', k[1]) if k else '?'}{extra}")
    keys = {s["key"] for s in sources if s["key"]}
    ref = sources[0]
    song = parse_key(a.key)[::2] if a.key else ref["key"]
    print("  → " + ("all agree" if len(keys) == 1 else
                   f"they disagree; reading sections against {key_label(song[0], 'mode', song[1])} "
                   f"({'given' if a.key else 'the best source'})"))
    song_dia = dia_of((song[0] + MODES[song[1]]["parent_major"]) % 12)

    # line up sections against the best source by name and order
    import difflib
    def merged(secs):
        out = []
        for name, ch in secs:
            if out and norm_section(out[-1][0]) == norm_section(name):
                out[-1] = (out[-1][0], out[-1][1] + ch)
            else:
                out.append((name, ch))
        return out
    ref_secs = merged(ref["secs"])
    rows = [[(name, ch)] + [None] * (len(sources) - 1) for name, ch in ref_secs]
    extra_rows = []
    for si, s in enumerate(sources[1:], 1):
        secs = merged(s["secs"])
        sm = difflib.SequenceMatcher(a=[norm_section(n) for n, _ in ref_secs],
                                     b=[norm_section(n) for n, _ in secs], autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
                for k in range(i2 - i1):
                    rows[i1 + k][si] = secs[j1 + k]
            elif op in ("insert", "replace"):
                for k in range(j1, j2):
                    extra_rows.append((s["kind"], secs[k][0]))
    print()
    for row in rows:
        name = row[0][0]
        sums = [section_summary(x[1], song_dia) if x else None for x in row]
        print(f"[{name}]")
        for s, x, sm_ in zip(sources, row, sums):
            if not sm_:
                print(f"  {s['kind']:<5} (no matching section)")
                continue
            out = ("; outside the song key: " + " ".join(DEFAULT_NAMES[p] for p in sm_["outside"])) if sm_["outside"] else ""
            label = f" as \"{x[0]}\"" if norm_section(x[0]) != norm_section(name) or x[0] != name else ""
            print(f"  {s['kind']:<5} {' '.join(sm_['chords'][:10])}{' …' if len(sm_['chords']) > 10 else ''}"
                  f"  (starts on {sm_['first']}{out}){label}")
        base = sums[0]
        for s, sm_ in list(zip(sources, sums))[1:]:
            if not sm_ or not base:
                continue
            share, only_a, only_b = chords_agree(base["set"], sm_["set"])
            diff_out = ([p for p in base["outside"] if p not in sm_["present"]]
                        + [p for p in sm_["outside"] if p not in base["present"]])
            same_out = not diff_out
            if share >= 0.75 and same_out and not only_a:
                print(f"    ✓ {ref['kind']} and {s['kind']} agree")
            else:
                bits = []
                if only_a:
                    bits.append(f"only the {ref['kind']} has {' '.join(sym_of(x) for x in only_a)}")
                if only_b:
                    bits.append(f"only the {s['kind']} has {' '.join(sym_of(x) for x in only_b)}")
                if not same_out:
                    bits.append("only one has " + " ".join(DEFAULT_NAMES[p] for p in diff_out) + " (outside the key)")
                print(f"    ✗ {ref['kind']} vs {s['kind']}: " + "; ".join(bits))
    # sections whose names didn't line up: find the closest by chords in the best source
    for kind, name in extra_rows:
        src = next(x for x in sources if x["kind"] == kind)
        ch = next(c for n, c in merged(src["secs"]) if n == name)
        mine = section_summary(ch, song_dia)
        best = max(ref_secs, key=lambda rs: chords_agree(section_summary(rs[1], song_dia)["set"], mine["set"])[0])
        share = chords_agree(section_summary(best[1], song_dia)["set"], mine["set"])[0]
        print(f"[{name}] only in the {kind}: {' '.join(mine['chords'][:10])}"
              + (f"; closest by chords: the {ref['kind']}'s [{best[0]}] ({share:.0%} shared)" if share >= 0.5 else ""))


# ---------------------------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("written-key", aliases=["shape-key"])
    s.add_argument("key"); s.add_argument("--capo", type=int, default=0); s.add_argument("--tuning")
    s.add_argument("--instrument", default="guitar")
    s.add_argument("--from-written", "--from-shape", dest="from_written", action="store_true")
    s.set_defaults(fn=cmd_written_key)

    s = sub.add_parser("mode"); s.add_argument("key"); s.set_defaults(fn=cmd_mode)

    s = sub.add_parser("positions")
    s.add_argument("key"); s.add_argument("--system", choices=["3nps", "4nps", "box"], default="3nps")
    s.add_argument("--position", type=int); s.add_argument("--labels", choices=["notes", "degrees"], default="notes")
    s.add_argument("--capo", type=int, default=0); s.add_argument("--tuning")
    s.add_argument("--instrument", choices=["guitar", "bass"], default="guitar")
    s.set_defaults(fn=cmd_positions)

    s = sub.add_parser("voicing"); s.add_argument("frets")
    s.add_argument("--capo", type=int, default=0); s.add_argument("--tuning"); s.set_defaults(fn=cmd_voicing)

    s = sub.add_parser("voicings"); s.add_argument("chord")
    s.add_argument("--boxes", action="store_true"); s.add_argument("--all", action="store_true")
    s.set_defaults(fn=cmd_voicings)

    s = sub.add_parser("chart-transpose"); s.add_argument("chart", type=Path)
    g = s.add_mutually_exclusive_group(required=True)
    g.add_argument("--to-capo", type=int); g.add_argument("--semitones", type=int)
    s.add_argument("--to-tuning"); s.add_argument("--out", type=Path); s.set_defaults(fn=cmd_chart_transpose)

    s = sub.add_parser("chart-compare"); s.add_argument("charts", type=Path, nargs="+")
    s.set_defaults(fn=cmd_chart_compare)

    s = sub.add_parser("key"); s.add_argument("file", type=Path)
    s.add_argument("--notes", action="store_true", help="use note weights, not inferred chords")
    s.set_defaults(fn=cmd_key)

    s = sub.add_parser("part"); s.add_argument("file", type=Path)
    s.add_argument("--track", help="tracks whose name contains this (default: all pitched tracks)")
    s.add_argument("--section", help="sections whose name contains this (default: all)")
    s.add_argument("--key", help="the song key, if known (default: read with `key`)")
    s.set_defaults(fn=cmd_part)

    s = sub.add_parser("sources"); s.add_argument("paths", type=Path, nargs="+")
    s.add_argument("--key", help="read sections against this song key (default: the best source)")
    s.set_defaults(fn=cmd_sources)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
