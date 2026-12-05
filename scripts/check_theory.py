# /// script
# requires-python = ">=3.11"
# ///
"""Check data/theory/*.toml against computed music theory.

Modes must be rotations of the major scale with the right parent major, relative minor and
brightness chain; every voicing must spell its chord (formula, optional degrees, bass note);
tuning names must match their MIDI notes; key signatures must follow the circle of fifths.

Usage:
    uv run scripts/check_theory.py
"""
import tomllib, re, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data" / "theory"
L = {n: tomllib.loads((D / f"{n}.toml").read_text()) for n in ["modes","scales","chords","tunings","keys","voicings","positions"]}
SEMI = {"1":0,"2":2,"3":4,"4":5,"5":7,"6":9,"7":11,"9":14,"11":17,"13":21}
def semi(d):
    m = re.fullmatch(r"(bb|b|#)?(\d+)", d); acc, n = m.groups()
    return SEMI[n] + {"bb":-2,"b":-1,"#":1,None:0}[acc]
err = []
MAJOR = [semi(d) for d in ["1","2","3","4","5","6","7"]]
# modes: each is a rotation of major; parent/relative offsets; brightness chain
modes = sorted(L["modes"]["mode"], key=lambda m: m["brightness"])
for m in modes:
    s = [semi(d) % 12 for d in m["degrees"]]
    p = m["parent_major"]
    # notes of mode (from tonic 0) must equal major scale on tonic p
    if sorted(s) != sorted(((x + p) % 12) for x in MAJOR): err.append(f"mode {m['id']}: parent_major {p} wrong")
    if (p + 9) % 12 != m["relative_minor"]: err.append(f"mode {m['id']}: relative_minor wrong")
    if m["characteristic"] not in m["degrees"]: err.append(f"mode {m['id']}: characteristic not a degree")
for a, b in zip(modes, modes[1:]):
    sa = set(a["degrees"]); sb = set(b["degrees"])
    diff = sorted(sa - sb); low = b["lowered_from_brighter"]
    if len(sa - sb) != 1: err.append(f"{a['id']}->{b['id']}: differ by {sa ^ sb}")
    elif semi(diff[0]) % 12 != (semi(low)) % 12 and diff[0].lstrip("#") != low: err.append(f"{b['id']}: lowered_from_brighter {low}, actual {diff}")
# chords + voicings
NAMES = {"C":0,"D":2,"E":4,"F":5,"G":7,"A":9,"B":11}
def pc(n): return (NAMES[n[0]] + n[1:].count("#") - n[1:].count("b")) % 12
quals = {}
for c in L["chords"]["chord"]:
    for s in c["symbols"]: quals.setdefault(s, c)
std = next(t for t in L["tunings"]["tuning"] if t["id"] == "guitar-standard")["midi"]
for v in L["voicings"]["voicing"]:
    sym = v["chord"]; m = re.fullmatch(r"([A-G][b#]?)(.*?)(?:/([A-G][b#]?))?", sym)
    root, suf, bass = m.groups()
    if suf not in quals: err.append(f"{sym}: unknown quality {suf!r}"); continue
    q = quals[suf]; r = pc(root)
    req = {(r + semi(d)) % 12 for d in q["formula"] if d not in q["optional"]}
    allowed = {(r + semi(d)) % 12 for d in q["formula"]}
    f = v["frets"].split("-") if "-" in v["frets"] else list(v["frets"])
    notes = [std[i] + int(x) for i, x in enumerate(f) if x != "x"]
    pcs = {n % 12 for n in notes}
    if not req <= pcs: err.append(f"{sym} {v['frets']}: missing {req - pcs}")
    extra = pcs - allowed - ({pc(bass)} if bass else set())
    if extra: err.append(f"{sym} {v['frets']}: extra notes {extra}")
    low = min(notes) % 12
    if low != (pc(bass) if bass else r): err.append(f"{sym} {v['frets']}: lowest note pc {low}")
# tunings
for t in L["tunings"]["tuning"]:
    if [ (pc(n)) for n in t["names"]] != [m % 12 for m in t["midi"]]: err.append(f"tuning {t['id']}: names vs midi")
# keys: circle of fifths
for k in L["keys"]["key"]:
    if (pc(k["major"]) - 7 * k["accidentals"]) % 12 != 0: err.append(f"key {k['major']}")
    if (pc(k["major"]) + 9) % 12 != pc(k["minor"]): err.append(f"key {k['major']} relative minor")
for s in L["scales"]["scale"]: [semi(d) for d in s["degrees"]]
print("checked:", {k: len(next(iter(v.values()))) for k, v in L.items()})
print("ERRORS:" if err else "all checks pass", *err, sep="\n  "); sys.exit(1 if err else 0)
