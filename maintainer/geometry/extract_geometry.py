#!/usr/bin/env python3
"""Read symbol boxes and terminal positions from an exported or printed calibration sheet.

    python extract_geometry.py build/calibration.svg build/calibration_index.json \
        --out ../../skills/plecs-layout/scripts/geometry.json --plecs-version 4.9

Use --base to add the blocks of the detail sheet to the table of the full sheet.
Needs PyMuPDF (maintainer tool only; the skills themselves use the standard library).

Method:
  1. Map the points of the SVG export or PDF print to schematic coordinates with the two
     fiducial wires. The SVG export is exact. The PDF print rounds positions.
  2. In each orientation cell (nothing connected), take the symbol box from all
     drawings, electrical terminals from the small circles PLECS draws on open
     terminals, and signal terminals from the outer end of the green port markers.
     Remove the constant print offset and snap to the 5 px grid. If the block rotates
     rigidly, snap the mean over its orientations, so that they all agree.
  3. In each numbering cell (one terminal wired), the wire ends at that terminal;
     this names the terminals of the 'right / not flipped' orientation.
  4. For the other orientations, pick the rotation/flip mapping that best carries
     the named terminals onto the measured points, and name them through it.
"""
from __future__ import annotations

import argparse
import itertools
import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import pymupdf

GRID = 5
RIGID_SPREAD = 4           # orientations of a rigid block agree within 2.6 px, others differ by 5 or more
WINDOW = (65, 75)          # half-size of a cell's window, schematic px
MARKER_MAX = 10            # terminal circles and port markers are smaller than this
LINE_MAX = 0.5             # a line in the SVG export has no width, so it is a lead and not a marker
DOT_MAX = 4                # the dot next to terminal 1 of some blocks is smaller than this
GREEN = (0.0, 0.698, 0.0)  # PLECS signal port colour
# The port colour of a commented-out block, in the PDF print and in the SVG export. The template
# of ToFile is such a block.
GREENS = (GREEN, (0.702, 0.910, 0.702), (0.639, 0.745, 0.639))
DISCS = ((1.0, 1.0, 1.0), (0.753, 0.753, 0.753))  # an open electrical terminal in the PDF and the SVG
INTERNAL_PORTS = {"SignalMux", "SignalDemux"}  # the input arrows can lie inside the narrow bar
# Blocks with markers so close together that only the larger scale of the detail sheet shows them.
DETAIL_ONLY = {"ThreePhaseMeter", "SignalSwitch"}


def near(a, b, tol=0.02):
    return all(abs(x - y) < tol for x, y in zip(a, b))


def find_fiducials(drawings, corners):
    """PDF positions of the two fiducial corners, at any print scale.

    Each fiducial is a U-shaped wire. Its corner is the left end of its top edge, a horizontal
    line of 60 px. The two edges are nearest to the top left and the bottom right of the print."""
    rects = [d["rect"] for d in drawings]
    (mx0, _), (mx1, _) = corners
    # the print reaches from about 50 px left of the first corner to 90 px right of the second
    scale = (max(r.x1 for r in rects) - min(r.x0 for r in rects)) / (mx1 - mx0 + 140)
    edges = [r for r in rects if r.height < 3 * scale and 50 * scale < r.width < 70 * scale]
    first = min(edges, key=lambda r: r.x0 + r.y0)
    last = max(edges, key=lambda r: r.x1 + r.y1)
    return (first.x0, first.y0), (last.x0, last.y0)


class Frame:
    def __init__(self, p0, p1, m0, m1):
        self.p0, self.m0 = p0, m0
        self.sx = (p1[0] - p0[0]) / (m1[0] - m0[0])
        self.sy = (p1[1] - p0[1]) / (m1[1] - m0[1])
        self.bias = (0.0, 0.0)

    def pt(self, x, y):
        return (self.m0[0] + (x - self.p0[0]) / self.sx - self.bias[0],
                self.m0[1] + (y - self.p0[1]) / self.sy - self.bias[1])

    def rect(self, r):
        (x0, y0), (x1, y1) = self.pt(r.x0, r.y0), self.pt(r.x1, r.y1)
        return (x0, y0, x1, y1)


def snap(v):
    return GRID * round(v / GRID)


def place(drawings, frame):
    """Pair each drawing with its box in schematic coordinates."""
    return [(d, frame.rect(d["rect"])) for d in drawings]


def cell_items(placed, pos, exclude=()):
    out = []
    for d, (x0, y0, x1, y1) in placed:
        cx, cy = (x0 + x1) / 2 - pos[0], (y0 + y1) / 2 - pos[1]
        if abs(cx) > WINDOW[0] or abs(cy) > WINDOW[1]:
            continue
        if any(abs((x0 + x1) / 2 - e[0]) < 22 and abs((y0 + y1) / 2 - e[1]) < 22 for e in exclude):
            continue
        out.append((d, (x0 - pos[0], y0 - pos[1], x1 - pos[0], y1 - pos[1])))
    return out


def _merge(rects, gap=6):
    """Merge marker pieces printed as separate paths (for example the two halves of an arrow)."""
    out = []
    for r in rects:
        for i, m in enumerate(out):
            if r[0] - gap < m[2] and m[0] - gap < r[2] and r[1] - gap < m[3] and m[1] - gap < r[3]:
                out[i] = (min(r[0], m[0]), min(r[1], m[1]), max(r[2], m[2]), max(r[3], m[3]))
                break
        else:
            out.append(r)
    return out


def extent(rects):
    """Box around all rects, or None if there are none."""
    if not rects:
        return None
    return (min(r[0] for r in rects), min(r[1] for r in rects),
            max(r[2] for r in rects), max(r[3] for r in rects))


def classify(items, symbol_box=None, internal_ports=False):
    """Split a cell's drawings into symbol parts, terminal circles, signal port markers, and
    the outline that separates the port markers from the symbol parts.

    symbol_box: outline to test port markers against; pass the unconnected cell's box for a
    numbering cell, whose wire would otherwise enlarge the outline."""
    body, outline, circles, ports = [], [], [], []
    for d, r in items:
        w, h = r[2] - r[0], r[3] - r[1]
        kinds = {i[0] for i in d["items"]}
        fill = d.get("fill")
        colour = fill or d.get("color")   # the SVG export keeps lines, which have no fill
        green = bool(colour) and any(near(colour, g) for g in GREENS)
        if green and LINE_MAX < min(w, h) and max(w, h) < MARKER_MAX:
            ports.append(r)
        elif "c" in kinds and max(w, h) < MARKER_MAX and fill and any(near(fill, c) for c in DISCS):
            circles.append(r)   # open electrical terminal: PLECS draws a small light disc
        elif "c" in kinds and max(w, h) < MARKER_MAX:
            continue            # the disc's black outline, sometimes fused with the lead line
        else:
            body.append(r)
            # green graphics and the dot next to terminal 1 can reach as far as the port markers
            if not green and max(w, h) >= DOT_MAX:
                outline.append(r)
    # A port marker sticks out past the symbol outline; green strokes inside it are symbol
    # graphics (for example the contacts of a Signal Switch).
    if symbol_box is None:
        symbol_box = extent(outline or body)
    if symbol_box and not internal_ports:
        x0, y0, x1, y1 = symbol_box
        outside = [r for r in ports if r[0] < x0 - 0.5 or r[2] > x1 + 0.5 or r[1] < y0 - 0.5 or r[3] > y1 + 0.5]
        body += [r for r in ports if r not in outside]
        ports = outside
    # port arrows of neighbouring terminals sit 10 px apart; the two halves of one arrow touch
    return body, _merge(circles, gap=1), _merge(ports, gap=0.5), symbol_box


def marker_keys(circles, ports):
    """Comparable marker positions, used to see which terminal lost its open-terminal marker."""
    return ([("c", (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, r[2] - r[0], r[3] - r[1]) for r in circles]
            + [("p", (r[0] + r[2]) / 2, (r[1] + r[3]) / 2, r[2] - r[0], r[3] - r[1]) for r in ports])


def terminal_points(circles, ports, body=()):
    pts = [((r[0] + r[2]) / 2, (r[1] + r[3]) / 2, "elec") for r in circles]
    if body:
        bx, by = (min(r[0] for r in body) + max(r[2] for r in body)) / 2, (min(r[1] for r in body) + max(r[3] for r in body)) / 2
    else:
        bx = by = 0.0
    for r in ports:
        cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
        # An arrow marker is short along the direction it points and long across it. Wires
        # attach at its outer end: the end of the short axis away from the symbol body.
        if (r[2] - r[0]) <= (r[3] - r[1]):
            pts.append((r[2] if cx > bx else r[0], cy, "sig"))
        else:
            pts.append((cx, r[3] if cy > by else r[1], "sig"))
    return pts  # same order as marker_keys(): circles, then ports


def wire_ends(items):
    """Endpoints of thin, long drawings (wire segments) in a numbering cell."""
    ends = []
    for d, r in items:
        w, h = r[2] - r[0], r[3] - r[1]
        if min(w, h) < 2.5 and max(w, h) > 6:
            if w >= h:
                ends += [(r[0], (r[1] + r[3]) / 2), (r[2], (r[1] + r[3]) / 2)]
            else:
                ends += [((r[0] + r[2]) / 2, r[1]), ((r[0] + r[2]) / 2, r[3])]
    return ends


TRANSFORMS = {}
for rot in range(4):
    for flip in (False, True):
        def t(p, rot=rot, flip=flip):
            x, y = p
            if flip:
                y = -y
            for _ in range(rot):
                x, y = -y, x
            return (x, y)
        TRANSFORMS[(rot, flip)] = t


ROTATION = {"right": 0, "down": 1, "left": 2, "up": 3}


def convention(orientation):
    """PLECS orientation as a TRANSFORMS key: Flipped mirrors the symbol along its own axis,
    then Direction rotates it clockwise in 90 degree steps. Learned from the asymmetric blocks
    of the calibration sheet (Ammeter, Voltmeter, MOSFET, ...), where only this mapping fits."""
    direction, flip = orientation.split("/")
    flipped = flip == "on"
    return ((ROTATION[direction] + (2 if flipped else 0)) % 4, flipped)


def _turn_back(p, orientation):
    """Carry a point measured in an orientation back into 'right/off'."""
    rot, flip = convention(orientation)
    x, y = TRANSFORMS[((4 - rot) % 4, False)](p)
    return (x, -y) if flip else (x, y)


def _rigid_mean(sets):
    """Mean of matching points over the orientations, or None if the orientations disagree."""
    if len({len(s) for s in sets}) != 1:
        return None
    means = []
    for p in sets[0]:
        same = [min(s, key=lambda q: (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) for s in sets]
        xs, ys = zip(*same)
        if max(max(xs) - min(xs), max(ys) - min(ys)) > RIGID_SPREAD:
            return None
        means.append((snap(statistics.mean(xs)), snap(statistics.mean(ys))))
    return means


def snap_orientations(printed):
    """Snap the unrounded (box, points) of each orientation of one block to the grid.

    The same position can differ by up to 2.6 px between the orientations of the print, so near a
    rounding limit it can snap to different grid lines. If a block rotates rigidly, take the mean
    over its orientations, snap that once and rotate it out again. A block that does not
    rotate rigidly keeps its own measured position in each orientation."""
    points = _rigid_mean([[_turn_back(p[:2], o) for p in pts] for o, (_, pts) in printed.items()])
    kinds = [k for _, _, k in next(iter(printed.values()))[1]] if printed else []
    out = {}
    for o, (box, pts) in printed.items():
        box = [snap(v) for v in box]
        if points:
            pts = [(*TRANSFORMS[convention(o)](p), k) for p, k in zip(points, kinds)]
            # the outer end of a port marker can be the edge of the box: keep the terminals in it
            box = [min(box[0], *(p[0] for p in pts)), min(box[1], *(p[1] for p in pts)),
                   max(box[2], *(p[0] for p in pts)), max(box[3], *(p[1] for p in pts))]
        else:
            pts = [(snap(x), snap(y), k) for x, y, k in pts]
        out[o] = (box, pts)
    return out


def map_terminals(named, measured, orientation):
    """Carry the named base terminals into an orientation and match them to measured points."""
    key = convention(orientation)
    t = TRANSFORMS[key]
    assign, worst = {}, 0.0
    for num, p in named.items():
        q = t(p)
        m = min(measured, key=lambda m: (m[0] - q[0]) ** 2 + (m[1] - q[1]) ** 2)
        worst = max(worst, ((m[0] - q[0]) ** 2 + (m[1] - q[1]) ** 2) ** 0.5)
        assign[num] = m
    return key, assign, worst


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("sheet", type=Path, help="SVG export or PDF print of the calibration model")
    ap.add_argument("index", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--plecs-version", required=True)
    ap.add_argument("--base", type=Path, help="table to update; blocks that are not on the sheet stay the same")
    args = ap.parse_args(argv)

    base_table = {"plecs_version": args.plecs_version, "blocks": {}}
    if args.base:
        base_table = json.loads(args.base.read_text(encoding="utf-8"))
        if base_table["plecs_version"] != args.plecs_version:
            ap.error(f"{args.base} is for PLECS {base_table['plecs_version']}, not {args.plecs_version}")

    page = pymupdf.open(args.sheet)[0]
    drawings = page.get_drawings()
    idx = json.loads(args.index.read_text(encoding="utf-8"))
    f0, f1 = idx["fiducials"]
    p0, p1 = find_fiducials(drawings, [f0["corner"], f1["corner"]])
    frame = Frame(p0, p1, f0["corner"], f1["corner"])

    groups = defaultdict(lambda: {"orient": {}, "numbered": {}})
    for c in idx["cells"]:
        key = (c["type"], c["variant"])
        if c["numbered"]:
            groups[key]["numbered"][c["numbered"]["terminal"]] = c
        else:
            groups[key]["orient"][f"{c['direction']}/{'on' if c['flipped'] else 'off'}"] = c

    # print offset: median distance of terminal circles from the grid
    res_x, res_y = [], []
    placed = place(drawings, frame)
    for g in groups.values():
        for c in g["orient"].values():
            _, circles, _, _ = classify(cell_items(placed, c["position"]))
            for r in circles:
                cx, cy = (r[0] + r[2]) / 2, (r[1] + r[3]) / 2
                res_x.append(cx - snap(cx))
                res_y.append(cy - snap(cy))
    frame.bias = (statistics.median(res_x), statistics.median(res_y)) if res_x else (0.0, 0.0)
    print(f"scale {frame.sx:.5f} x {frame.sy:.5f} pt/px, print offset {frame.bias[0]:+.2f}, {frame.bias[1]:+.2f} px")

    placed = place(drawings, frame)

    table, problems, notes = base_table["blocks"], [], []
    for (kind, variant), g in sorted(groups.items()):
        if kind in DETAIL_ONLY and not idx.get("detail"):
            notes.append(f"{kind}: not read here, use the detail sheet")
            continue
        internal = kind in INTERNAL_PORTS
        measured = {}
        for o, c in g["orient"].items():
            body, circles, ports, _ = classify(cell_items(placed, c["position"]), internal_ports=internal)
            allr = body + circles + ports
            if not allr:
                problems.append(f"{kind}/{variant} {o}: nothing drawn")
                continue
            box = [min(r[0] for r in allr), min(r[1] for r in allr),
                   max(r[2] for r in allr), max(r[3] for r in allr)]
            measured[o] = (box, terminal_points(circles, ports, body))
        measured = snap_orientations(measured)
        base = measured.get("right/off")
        if not base:
            problems.append(f"{kind}/{variant}: no right/off cell")
            continue
        named = {}
        bc = g["orient"]["right/off"]
        bbody, bcirc, bport, bbox = classify(cell_items(placed, bc["position"]), internal_ports=internal)
        base_markers = marker_keys(bcirc, bport)
        base_pts = terminal_points(bcirc, bport, bbody)
        for num, c in sorted(g["numbered"].items()):
            items = cell_items(placed, c["position"],
                               exclude=[tuple(c["numbered"]["partner_position"])])
            _, ncirc, nport, _ = classify(items, bbox, internal_ports=internal)
            now = marker_keys(ncirc, nport)
            # a connected terminal loses its open-terminal disc, or (signal ports) its arrow changes
            # shape; disc sizes vary with print quantisation, so only port sizes are compared
            missing = [i for i, (k, x, y, w, h) in enumerate(base_markers)
                       if not any(k == k2 and abs(x - x2) < 2.5 and abs(y - y2) < 2.5
                                  and (k == "c" or (abs(w - w2) < 3 and abs(h - h2) < 3))
                                  for k2, x2, y2, w2, h2 in now)]
            if not missing:
                notes.append(f"{kind}/{variant}: terminal {num} absent in this configuration, dropped")
                continue
            if len(missing) == 1:
                x, y, _ = base_pts[missing[0]] if missing[0] < len(base_pts) else (None, None, None)
                p = (snap(x), snap(y)) if x is not None else None
            else:
                # fall back to the wire end closest to a drawn terminal
                ends = [(snap(x), snap(y)) for x, y in wire_ends(items)]
                cands = [(x, y) for x, y, _ in base[1]]
                p = (min(cands, key=lambda q: min((q[0] - e[0]) ** 2 + (q[1] - e[1]) ** 2 for e in ends))
                     if ends and cands else None)
                problems.append(f"{kind}/{variant}: terminal {num} by wire end ({len(missing)} markers changed)")
            if p is None:
                problems.append(f"{kind}/{variant}: terminal {num} not found")
                continue
            if p in named.values():
                problems.append(f"{kind}/{variant}: terminals share point {p}")
                continue
            named[num] = p
        if len(named) != len(base[1]):
            problems.append(f"{kind}/{variant}: {len(named)} named terminals, {len(base[1])} drawn")
        entry = {}
        for o, (box, pts) in measured.items():
            if not named or not pts:
                if named:
                    notes.append(f"{kind}/{variant} {o}: no terminal markers found; orientation left out")
                else:
                    entry[o] = {"box": box, "terminals": {}}
                continue
            mapping, assign, worst = map_terminals(named, [(x, y) for x, y, _ in pts], o)
            if len(set(assign.values())) != len(assign):
                # overlapping port markers (tiny blocks); leave the orientation out rather than guess
                notes.append(f"{kind}/{variant} {o}: two terminals map to one point; orientation left out")
                continue
            elif worst > 10:
                notes.append(f"{kind}/{variant} {o}: symbol does not rotate rigidly (off by {worst:.0f} px); measured points used")
            entry[o] = {"box": box, "terminals": {str(n): list(p) for n, p in sorted(assign.items())},
                        "mapping": list(mapping)}
        table.setdefault(kind, {})[variant] = entry

    args.out.write_text(json.dumps({"plecs_version": args.plecs_version,
                                    "source": "maintainer/geometry calibration sheet",
                                    "blocks": table}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{sum(len(v) for v in table.values())} block variants written to {args.out}")
    for n in notes:
        print("note:", n)
    for p in problems:
        print("problem:", p)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
