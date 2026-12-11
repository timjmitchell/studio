# /// script
# requires-python = ">=3.11"
# ///
"""Read a Boss ES-8 Editor export (.bel) and list its patches. Read-only.

A .bel file is plain JSON: `system` (61 ID_SYSTEM_* settings) and `patch` (800 patches,
index = bank * 8 + number - 1). The decoding is written up in data/user-notes/boss-es-8.md §5.

Usage:
    uv run agents/es-8/es8.py [FILE]               every used patch: name, chain, loops on, output
    uv run agents/es-8/es8.py [FILE] --show 02.3   one patch, decoded, then every raw field
    uv run agents/es-8/es8.py [FILE] --bank 2      one bank

FILE defaults to the newest *.bel in ~/Downloads.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

LOOPS = ["L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8", "V"]  # ID_PATCH_LOOP_SW_LOOP order
EMPTY_NAME = "BOSS ES-8"
OUTPUTS = {0: "OUT1", 1: "OUT2", 2: "OUT1&2"}
INPUTS = {0: "IN1", 1: "IN2"}
MIXER = {0: "AUTO", 1: "MANUAL"}

# ID_PATCH_LOOP_POSITION is a token stream from the OUTPUT end, terminated by 9.
# 0 = V, 1-8 = loops. Two split brackets: 12/11/10 and 15/14/13 are split / divider / merge
# when read from the input side (observed against the Editor 2026-12-04; split meaning inferred).
POS = {0: "V", **{n: f"L{n}" for n in range(1, 9)}}
SPLIT = {12: "[", 11: "|", 10: "]", 15: "[", 14: "|", 13: "]"}


def name(p: dict) -> str:
    return "".join(map(chr, p["ID_PATCH_NAME"])).rstrip()


def chain(p: dict) -> str:
    """Signal order from the input, with splits as [branch a | branch b]."""
    pos = p["ID_PATCH_LOOP_POSITION"]
    toks = pos[: pos.index(9)] if 9 in pos else pos[:9]
    out = []
    for t in reversed(toks):
        out.append(POS.get(t) or SPLIT.get(t) or f"?{t}")
    s = " ".join(out)
    return s.replace("[ ", "[").replace(" ]", "]")


def loops_on(p: dict) -> str:
    on = [LOOPS[i] for i, v in enumerate(p["ID_PATCH_LOOP_SW_LOOP"]) if v]
    return ",".join(on) or "-"


def midi_sent(p: dict) -> str:
    """Program changes sent on patch select. PC 0 = OFF per the manual (OFF, 1-128)."""
    parts = []
    for ch, pc in zip(p["ID_PATCH_MIDI_TX_CH"], p["ID_PATCH_MIDI_PC"]):
        if pc:
            parts.append(f"PC{pc}@ch{ch}")
    return " ".join(parts)


def label(i: int) -> str:
    return f"{i // 8:02d}.{i % 8 + 1}"


def default_file() -> Path:
    files = sorted(Path.home().joinpath("Downloads").glob("*.bel"), key=lambda f: f.stat().st_mtime)
    if not files:
        raise SystemExit("no .bel file in ~/Downloads; pass FILE")
    return files[-1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file", nargs="?", type=Path)
    ap.add_argument("--show", help="one patch, e.g. 02.3")
    ap.add_argument("--bank", type=int)
    a = ap.parse_args()

    path = a.file or default_file()
    d = json.loads(path.read_text())
    if d.get("target") != "ES-8":
        raise SystemExit(f"{path}: not an ES-8 export (target={d.get('target')!r})")
    patches = d["patch"]
    cur = d["system"].get("ID_SYSTEM_CURRENT_NUM")

    if a.show:
        bank, num = a.show.split(".")
        i = int(bank) * 8 + int(num) - 1
        p = patches[i]
        print(f"{label(i)}  {name(p)}")
        print(f"  chain   IN → {chain(p)} → {OUTPUTS.get(p['ID_PATCH_OUTPUT_SELECT'], '?')}")
        print(f"  on      {loops_on(p)}")
        print(f"  input   {INPUTS.get(p['ID_PATCH_INPUT_SELECT'], '?')}  mixer {MIXER.get(p['ID_PATCH_MIXER_MODE'], '?')}"
              f"  bpm {p['ID_PATCH_MASTER_BPM']}  midi {midi_sent(p) or '-'}")
        print("  raw:")
        for k, v in p.items():
            if k != "ID_PATCH_NAME":
                print(f"    {k.removeprefix('ID_PATCH_')}: {v}")
        return

    print(f"# {path}  (current patch on export: {label(cur) if cur is not None else '?'})")
    for i, p in enumerate(patches):
        n = name(p)
        if n == EMPTY_NAME or (a.bank is not None and i // 8 != a.bank):
            continue
        out = OUTPUTS.get(p["ID_PATCH_OUTPUT_SELECT"], "?")
        print(f"{label(i)}  {n:18} on={loops_on(p):22} {out:6}  {chain(p)}  {midi_sent(p)}")


if __name__ == "__main__":
    main()
