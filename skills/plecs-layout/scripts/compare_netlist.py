#!/usr/bin/env python3
"""Check that two PLECS models have the same circuit (standard library only).

Use it after a layout-only change (redraw, tidy, re-route). The old file is the
reference: nothing else has to declare the intended netlist.

Usage:
    python compare_netlist.py OLD.plecs NEW.plecs [--json]

Exit code 0 when the circuits are equal, 1 when they differ.

Compared, on every schematic level:
- each component: path, name, type, fields and child blocks (parameters,
  probe signals), with the layout keys in LAYOUT_KEYS removed;
- the electrical nets: wire trees with their junctions, electrical Labels with
  the same tag and scope, and all Ground blocks as one node;
- the signal nets: signal trees and Goto/From pairs, with the driver marked.

Goto, From, Label and Ground blocks only make connections. They are removed
from the net lists, so a redraw can replace a wire by a tag pair. Subsystem
ports are matched by their own terminals, not resolved through the frame.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plecs_file as pf  # noqa: E402

# Keys that only change the drawing or the GUI state. Extend when a GUI resave adds one.
LAYOUT_KEYS = {"Position", "Direction", "Flipped", "LabelPosition", "Show", "Frame", "Location", "State"}
TAGS = {"Goto": "Signal", "From": "Signal", "Label": "Wire"}
GROUND = ("<ground>",)


def _canonical(block):
    """A block without its layout keys and its nested Schematic, as a sortable tuple."""
    fields = tuple(sorted((k, v) for k, v in block.fields if k not in LAYOUT_KEYS))
    children = tuple(sorted(_canonical(c) for c in block.children if c.kind != "Schematic"))
    return block.kind, fields, children


def _params(block):
    return {p.get("Variable"): p.get("Value") for p in block.children_of("Parameter")}


def circuit(text):
    """Return (components, nets) of a model.

    components maps "/path/name" to its canonical block. nets is a set of
    frozensets; a member is ("Wire", path, name, terminal) or
    ("Signal", path, name, terminal, "out"|"in"), or GROUND.
    """
    sch = pf.schematic(pf.parse(text))
    if sch is None:
        raise ValueError("no Schematic block found")
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    components, raw, tags, aids = {}, {}, defaultdict(list), set()

    def ends(conn, path, out, root=True):
        if root and conn.get("SrcComponent"):
            out.append((path, conn.get("SrcComponent"), str(conn.get("SrcTerminal")), "out"))
        if conn.get("DstComponent"):
            out.append((path, conn.get("DstComponent"), str(conn.get("DstTerminal")), "in"))
        for branch in conn.children_of("Branch"):
            ends(branch, path, out, False)
        return out

    def walk(level, path):
        for c in level.children_of("Component"):
            name, kind = c.get("Name"), c.get("Type")
            key = f"{path.rstrip('/')}/{name}"
            if kind in TAGS:
                vis = c.param("Visibility")
                scope = path if vis == "2" else "<global>" if vis == "1" else f"<visibility {vis}>"
                tags[(TAGS[kind], c.param("Tag"), scope)].append((path, name))
                aids.add((path, name))
            elif kind == "Ground":
                aids.add((path, name))
                union(("Wire", path, name, "1"), GROUND)
            else:
                components[key] = _canonical(c)
                raw[key] = c
            nested = c.child("Schematic")
            if nested is not None:
                walk(nested, key)
        for conn in level.children_of("Connection"):
            kind = conn.get("Type")
            pins = [(kind, p, n, t) + ((role,) if kind == "Signal" else ())
                    for p, n, t, role in ends(conn, path, [])]
            for pin in pins:
                find(pin)
            for pin in pins[1:]:
                union(pins[0], pin)

    walk(sch, "/")
    for (kind, _, _), members in tags.items():
        # A tag block has one terminal; join every tag block's terminal, whatever its role.
        pins = [pin for pin in parent if pin != GROUND and pin[0] == kind and (pin[1], pin[2]) in members]
        for pin in pins[1:]:
            union(pins[0], pin)

    groups = defaultdict(set)
    for pin in list(parent):
        if pin == GROUND or (pin[1], pin[2]) not in aids:
            groups[find(pin)].add(pin)
    nets = {frozenset(g) for g in groups.values() if len(g) > 1}
    return components, raw, nets


def _show(pin):
    if pin == GROUND:
        return "ground"
    path = pin[1].rstrip("/")
    text = f"{path}/{pin[2]}:{pin[3]}"
    return text + (" (driver)" if len(pin) == 5 and pin[4] == "out" else "")


def compare(old_text, new_text):
    """List the circuit differences between two model texts; empty when equal."""
    old_c, old_raw, old_n = circuit(old_text)
    new_c, new_raw, new_n = circuit(new_text)
    findings = []
    for key in sorted(old_c.keys() - new_c.keys()):
        findings.append(f"component {key} only in the old model")
    for key in sorted(new_c.keys() - old_c.keys()):
        findings.append(f"component {key} only in the new model")
    for key in sorted(old_c.keys() & new_c.keys()):
        if old_c[key] == new_c[key]:
            continue
        a, b = _params(old_raw[key]), _params(new_raw[key])
        changed = [f"{v} {a.get(v)!r} -> {b.get(v)!r}" for v in sorted(a.keys() | b.keys(), key=str)
                   if a.get(v) != b.get(v)]
        findings.append(f"component {key} differs: " + ("; ".join(changed) or "fields or child blocks"))
    for label, nets in (("old", old_n - new_n), ("new", new_n - old_n)):
        for net in sorted(nets, key=lambda n: sorted(map(_show, n))):
            findings.append(f"net only in the {label} model: " + ", ".join(sorted(map(_show, net))))
    return findings


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Check that two PLECS models have the same circuit.")
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--json", action="store_true", help="print the findings as a JSON list")
    args = ap.parse_args(argv)
    findings = compare(Path(args.old).read_text(encoding="utf-8"), Path(args.new).read_text(encoding="utf-8"))
    if args.json:
        print(json.dumps(findings, indent=2))
    elif findings:
        print("\n".join(findings))
    else:
        print("same circuit")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
