# /// script
# requires-python = ">=3.11"
# ///
"""Query and validate the structured studio inventory in data/inventory/*.toml.

This is the one door to the studio's devices: find a unit, then `show` it to see every level
there is for it (user note, catalog, manual, preferences). Units (with ports) and connections
(one file per rig) are loaded together.
Port specs may use ranges, which are expanded:
    { id = "in-{n}", range = [1, 4], label = "MIC/LINE {n}" }  → in-1 … in-4
    { id = "monitor-{ch}", channels = ["L", "R"] }              → monitor-L, monitor-R

Usage:
    uv run scripts/inventory.py check                 # validate refs, port use, duplicates
    uv run scripts/inventory.py units [--kind K]      # list units
    uv run scripts/inventory.py ports <unit>          # a unit's ports and what's on them
    uv run scripts/inventory.py trace <unit[:port]>   # follow signal upstream and downstream
    uv run scripts/inventory.py find <text>           # search ids, names, labels, notes
    uv run scripts/inventory.py show <unit>           # one device: its facts and where to go deeper
    uv run scripts/inventory.py kinds [--apply]       # compare units with Tim's gear vocabulary;
                                                      # --apply writes the proposed `kinds` lists
    uv run scripts/inventory.py places                # room → furniture → units, and what has no place
"""
from __future__ import annotations

import argparse
import re
import sys
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "data" / "inventory"


def expand(spec: dict) -> list[dict]:
    if "range" in spec:
        lo, hi = spec["range"]
        keys = [("n", n) for n in range(lo, hi + 1)]
    elif "channels" in spec:
        keys = [("ch", c) for c in spec["channels"]]
    else:
        return [dict(spec)]
    out = []
    for var, val in keys:
        p = {k: v for k, v in spec.items() if k not in ("range", "channels")}
        p["id"] = spec["id"].replace("{%s}" % var, str(val))
        p["label"] = spec.get("label", "").replace("{%s}" % var, str(val))
        out.append(p)
    return out


def load():
    units, conns, places, errors = {}, [], {}, []
    for f in sorted(INV.glob("*.toml")):
        data = tomllib.loads(f.read_text())
        for u in data.get("unit", []):
            if u["id"] in units:
                errors.append(f"duplicate unit id {u['id']} ({f.name})")
            ports = {}
            for spec in u.get("ports", []):
                for p in expand(spec):
                    if p["id"] in ports:
                        errors.append(f"duplicate port {u['id']}:{p['id']}")
                    ports[p["id"]] = p
            u["ports"], u["_file"] = ports, f.name
            units[u["id"]] = u
        for c in data.get("connections", []):
            c["rig"], c["_file"] = data.get("rig", "?"), f.name
            conns.append(c)
        for pl in data.get("place", []):
            places[pl["id"]] = pl
    for u in units.values():
        pl = u.get("place")
        if pl and pl != "?" and pl not in places:
            errors.append(f"unknown place for {u['id']}: {pl}")
    for pl in places.values():
        if pl.get("in") and pl["in"] not in places:
            errors.append(f"place {pl['id']} is in unknown place {pl['in']}")
    return units, conns, places, errors


def port_of(units, ref):
    unit, _, port = ref.partition(":")
    u = units.get(unit)
    return u, (u["ports"].get(port) if u and port else None)


def check(units, conns, places, errors) -> int:
    used_out, used_in = defaultdict(list), defaultdict(list)
    for c in conns:
        for end in ("from", "to"):
            u, p = port_of(units, c[end])
            if not u:
                errors.append(f"unknown unit in {end}: {c[end]} ({c['_file']})")
            elif not p:
                errors.append(f"unknown port in {end}: {c[end]} ({c['_file']})")
        fu, fp = port_of(units, c["from"])
        tu, tp = port_of(units, c["to"])
        if fp and fp.get("direction") == "in":
            errors.append(f"connection starts at an input: {c['from']}")
        if tp and tp.get("direction") == "out":
            errors.append(f"connection ends at an output: {c['to']}")
        if c.get("medium", "physical") == "physical" and c.get("signal") != "data":
            used_out[c["from"]].append(c["to"])
            used_in[c["to"]].append(c["from"])
    for port, srcs in used_in.items():
        if len(srcs) > 1:
            errors.append(f"input {port} has several physical sources: {srcs}")
    for port, dsts in used_out.items():
        if len(dsts) > 1:
            errors.append(f"output {port} feeds several physical cables: {dsts}")
    unknown = [
        f"{u['id']}: {k}"
        for u in units.values()
        for k, v in {**u, **u.get("product", {})}.items()
        if v in ("?", "owned?") or (isinstance(v, str) and v.endswith("?"))
    ]
    nports = sum(len(u["ports"]) for u in units.values())
    print(f"{len(units)} units, {nports} ports, {len(conns)} connections, {len(places)} places")
    if unknown:
        print(f"\nopen values ({len(unknown)}):")
        print("  " + "\n  ".join(unknown))
    if errors:
        print(f"\nerrors ({len(errors)}):")
        print("  " + "\n  ".join(errors))
        return 1
    print("\nno errors")
    return 0


def describe_conn(c, other):
    bits = [c.get("medium", "physical")]
    if c.get("notes"):
        bits.append(c["notes"])
    return f"{other}  [{', '.join(bits)}; {c.get('confidence', '?')}]"


def ports(units, conns, unit_id):
    u = units.get(unit_id)
    if not u:
        sys.exit(f"no unit {unit_id}")
    print(f"{u['id']} — {u['name']} ({u.get('kind')}, {u.get('status')})")
    for pid, p in u["ports"].items():
        ref = f"{unit_id}:{pid}"
        links = [describe_conn(c, "→ " + c["to"]) for c in conns if c["from"] == ref]
        links += [describe_conn(c, "← " + c["from"]) for c in conns if c["to"] == ref]
        arrow = {"in": "in ", "out": "out", "bidirectional": "i/o"}.get(p.get("direction"), "   ")
        print(f"  {arrow} {pid:<16} {p.get('label', ''):<24} " + ("; ".join(links) if links else "—"))


def trace(units, conns, ref):
    unit, _, port = ref.partition(":")
    if unit not in units:
        sys.exit(f"no unit {unit}")
    starts = [ref] if port else [f"{unit}:{p}" for p in units[unit]["ports"]]
    by_from, by_to = defaultdict(list), defaultdict(list)
    for c in conns:
        if c.get("signal") == "data":
            continue
        by_from[c["from"]].append(c)
        by_to[c["to"]].append(c)

    def walk(node, index, key, arrow, depth, seen):
        for c in index.get(node, []):
            nxt = c[key]
            print("  " * depth + f"{arrow} {describe_conn(c, nxt)}")
            if nxt in seen:
                continue
            seen.add(nxt)
            nu = nxt.split(":")[0]
            nunit = units.get(nu, {})
            if "mix" in nunit.get("functions", []) or "switcher" in (nunit.get("kinds") or [nunit.get("kind")]):
                # Mixers and switchers route by state (Console sends and mirrors, the selected
                # amp/cab, ES-8 loops), not by cabling. Stop and say so.
                verb = "mixed" if "mix" in nunit.get("functions", []) else "switched"
                print("  " * (depth + 1) + f"⋯ {verb} inside {nu}: depends on its current state")
                continue
            # Passive unit: continue through the far side. Keep the channel when ports share a
            # suffix (snake box-5 → tail-5); otherwise any other port (DI in → out).
            here_port = nxt.split(":", 1)[1]
            want = ("in", "bidirectional") if key == "from" else ("out", "bidirectional")
            others = [p for p, spec in units.get(nu, {}).get("ports", {}).items()
                      if p != here_port and spec.get("direction") in want]
            suffix = here_port.rsplit("-", 1)[-1] if "-" in here_port else None
            same = [p for p in others if suffix and p.rsplit("-", 1)[-1] == suffix]
            for p in same or others:
                ref = f"{nu}:{p}"
                if not index.get(ref):
                    print("  " * (depth + 1) + f"⋯ {ref}: nothing connected")
                    continue
                walk(ref, index, key, arrow, depth + 1, seen)

    for s in starts:
        if not (by_from.get(s) or by_to.get(s)):
            continue
        print(s)
        walk(s, by_to, "from", "←", 1, {s})
        walk(s, by_from, "to", "→", 1, {s})


def show_places(units, places):
    kids = defaultdict(list)
    for pl in places.values():
        kids[pl.get("in")].append(pl["id"])
    here = defaultdict(list)
    for u in units.values():
        here[u.get("place", "?")].append(u["id"])

    def walk(pid, depth):
        pl = places[pid]
        extra = f" — {pl['position']}" if pl.get("position") else ""
        print("  " * depth + f"{pl['name']} [{pid}]{extra}")
        for uid in sorted(here.get(pid, [])):
            print("  " * (depth + 1) + f"· {units[uid]['name']}")
        for k in kids.get(pid, []):
            walk(k, depth + 1)

    for root in kids.get(None, []):
        walk(root, 0)
    unplaced = sorted(
        u["id"] for u in units.values()
        if u.get("place", "?") == "?" and "runs_on" not in u   # software has no physical place
    )
    if unplaced:
        print(f"\nno place yet ({len(unplaced)}): " + ", ".join(unplaced))


def find(units, conns, text):
    t = text.lower()
    for u in units.values():
        hay = " ".join(str(v) for k, v in u.items() if k != "ports").lower()
        if t in hay:
            print(f"unit  {u['id']} — {u['name']}")
        for pid, p in u["ports"].items():
            if t in " ".join(str(v) for v in p.values()).lower():
                print(f"port  {u['id']}:{pid} — {p.get('label')}")
    for c in conns:
        if t in " ".join(str(v) for v in c.values()).lower():
            print(f"conn  {c['from']} → {c['to']} ({c.get('notes', '')})")


VOCAB = ROOT / "docs" / "ontology" / "gear-vocabulary.md"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def read_vocab() -> dict[str, dict]:
    """Read the kinds (### headings under Hardware, Software and Effects) from gear-vocabulary.md."""
    text = re.sub(r"<!--.*?-->", "", VOCAB.read_text(), flags=re.S)
    kinds, section, cur, field = {}, None, None, None
    for line in text.splitlines():
        if line.startswith("## "):
            section, cur = line[3:].strip(), None
        elif line.startswith("### ") and section in ("Hardware", "Software", "Effects"):
            label = line[4:].strip()
            cur = kinds.setdefault(slug(label), {"label": label, "alts": [], "replaces": [], "units": [], "broader": None})
        elif cur is not None:
            b = re.match(r"- Broader:\s*(.+)", line)
            if b:
                cur["broader"], field = slug(b.group(1)), None
                continue
            m = re.match(r"- (Other names|Replaces|Units):(.*)", line)
            if m:
                field, rest = m.group(1), m.group(2)
            elif line.startswith("  ") and field:
                rest = line
            else:
                field = None
                continue
            if field == "Replaces":
                cur["replaces"] += re.findall(r"`([^`]+)`", rest)
            else:
                key = "alts" if field == "Other names" else "units"
                cur[key] += [x.strip() for x in rest.split(",") if x.strip()]
    return kinds


def narrower(kind: str) -> set[str]:
    """A kind and every kind under it, following the vocabulary's Broader lines."""
    vocab, out, todo = read_vocab(), {kind}, [kind]
    while todo:
        k = todo.pop()
        for kid, v in vocab.items():
            if v["broader"] == k and kid not in out:
                out.add(kid)
                todo.append(kid)
    return out


def resolve(units, name: str):
    n = norm(name)
    for u in units.values():
        if n in (norm(u["id"]), norm(u["name"])) or n.rstrip("s") == norm(u["id"]):
            return u["id"]
    return None


def kinds_report(units, apply: bool) -> int:
    vocab = read_vocab()
    by_old = {old: k for k, v in vocab.items() for old in v["replaces"]}
    listed = {}                      # unit id -> kinds Tim listed it under
    missing = []                     # names Tim listed that aren't in the inventory
    for k, v in vocab.items():
        for name in v["units"]:
            uid = resolve(units, name)
            if uid:
                listed.setdefault(uid, []).append(k)
            else:
                missing.append((name, k))
    proposals, unmapped, unlisted = {}, defaultdict(list), []
    for u in units.values():
        if u.get("status") != "owned":
            continue
        current = u.get("kinds") or [u.get("kind", "")]
        out = []
        for c in current:
            k = c if c in vocab else by_old.get(c)
            if k:
                out.append(k)
            else:
                unmapped[c].append(u["id"])
        if u["id"] in listed:
            # Tim's listing wins: keep the mapped kinds he also listed (in order), then add the rest.
            mine = listed[u["id"]]
            out = [k for k in out if k in mine] + [k for k in mine if k not in out]
        if u["id"] not in listed:
            unlisted.append(u["id"])
        if out and out != u.get("kinds"):
            proposals[u["id"]] = out
    print(f"{len(vocab)} kinds in {rel(VOCAB)}")
    print(f"\nProposed kinds ({len(proposals)} units; the first is the default):")
    for uid, ks in proposals.items():
        extra = "" if ks == [by_old.get(units[uid].get("kind"), ks[0])] else "   ← more than one, or differs from the mapping"
        print(f"  {uid:<30} {ks}{extra}")
    if missing:
        print("\nListed in the vocabulary but not in the inventory (add a unit?):")
        for name, k in missing:
            print(f"  {name!r} under {k}")
    if unmapped:
        print("\nInventory kinds no vocabulary kind replaces:")
        for c, ids in unmapped.items():
            print(f"  {c or '(none)'}: {', '.join(ids)}")
    if unlisted:
        print(f"\nOwned units Tim hasn't listed under any kind ({len(unlisted)}): " + ", ".join(unlisted))
    if apply:
        write_kinds(units, proposals)
    return 0


def write_kinds(units, proposals) -> None:
    """Replace each unit's `kind = "..."` line with a `kinds = [...]` list in its TOML file."""
    files = defaultdict(list)
    for uid, ks in proposals.items():
        files[units[uid]["_file"]].append((uid, ks))
    for fname, items in files.items():
        path = INV / fname
        text = path.read_text()
        for uid, ks in items:
            block = re.compile(r'(id = "%s"\n(?:(?!\[\[).*\n)*?)kinds? = (?:"[^"]*"|\[[^\]]*\])' % re.escape(uid))
            new = "kinds = [" + ", ".join(f'"{k}"' for k in ks) + "]"
            text, n = block.subn(lambda m: m.group(1) + new, text, count=1)
            if not n:
                print(f"  could not rewrite {uid} in {fname}")
        path.write_text(text)
        print(f"  wrote {fname} ({len(items)} units)")


def rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def show(units, conns, uid) -> int:
    """Print one unit's facts and every place to go deeper, from the shallowest level down."""
    u = units.get(uid)
    if not u:
        print(f"no unit {uid!r}; try: uv run scripts/inventory.py find <text>")
        return 1
    print(f"{u['id']} — {u['name']}")
    for k in ("kinds", "kind", "status", "place", "runs_on"):
        if u.get(k):
            print(f"  {k}: {u[k]}")
    if u.get("product"):
        print("  product: " + ", ".join(f"{k} {v}" for k, v in u["product"].items()))
    print(f"  inventory: data/inventory/{u['_file']} ({len(u['ports'])} ports)")
    for part in u.get("parts", []):
        print(f"  part: {part['name']} (on {part.get('on', '?')}; manual {part.get('manual', '?')})")
    mine = [c for c in conns if c["from"].split(":")[0] == uid or c["to"].split(":")[0] == uid]
    for c in mine:
        print(f"  wired: {c['from']} → {c['to']}")
    print("Go deeper:")
    found = []
    notes = u.get("user_notes") or rel(ROOT / "data" / "user-notes" / f"{uid}.md")
    for path, what in [
        (notes, "user note: how this unit is set up, read and controlled"),
        (rel(ROOT / "data" / "user-notes" / f"{uid}.toml"), "setup facts: file locations, read and control paths, checks"),
        (u.get("catalog") or rel(ROOT / "data" / "catalogs" / f"{uid}.toml"), "catalog: its nouns, with pointers into the manual and the studio"),
        (rel(ROOT / "docs" / "ontology" / "vocab" / f"{uid}.toml"), "vocabulary: its terms mapped to concepts (early sample)"),
    ]:
        if (ROOT / path).exists():
            found.append(f"  {what}\n    {path}")
    manuals = u.get("manual", [])
    for m in [manuals] if isinstance(manuals, str) else manuals:
        found.append(f"  manual (search with the kb skill)\n    {m}")
    prefs = ROOT / "docs" / "studio" / "preferences.md"
    text = prefs.read_text()
    if uid in text or u["name"] in text:
        found.append(f"  studio preferences and setups that involve it\n    {rel(prefs)}")
    print("\n".join(found) if found else "  nothing yet beyond the inventory")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "units", "ports", "trace", "find", "show", "kinds", "places"])
    ap.add_argument("arg", nargs="?")
    ap.add_argument("--kind")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    units, conns, places, errors = load()
    if a.cmd == "check":
        return check(units, conns, places, errors)
    if a.cmd == "places":
        show_places(units, places)
        return 0
    if a.cmd == "units":
        for u in units.values():
            wanted = narrower(a.kind) if a.kind else None
            if not wanted or wanted & set(u.get("kinds") or [u.get("kind")]):
                ks = ", ".join(u.get("kinds") or [u.get("kind", "")])
                print(f"{u['id']:<24} {ks:<34} {u.get('status', ''):<8} {u['name']}")
    elif a.cmd == "ports":
        ports(units, conns, a.arg)
    elif a.cmd == "trace":
        trace(units, conns, a.arg)
    elif a.cmd == "find":
        find(units, conns, a.arg)
    elif a.cmd == "show":
        return show(units, conns, a.arg)
    elif a.cmd == "kinds":
        return kinds_report(units, a.apply)
    return 0


if __name__ == "__main__":
    sys.exit(main())
