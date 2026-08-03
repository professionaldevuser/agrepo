#!/usr/bin/env python3
"""Sanity checks over a generated .drawio file.

Catches the mistakes that make draw.io refuse to render a page: an edge
pointing at an id that does not exist, a duplicate id, a child whose parent is
missing, and boxes that overlap or spill outside their parent.
"""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from drawio_lib import label_height  # noqa: E402


def rect(cell):
    geo = cell.find("mxGeometry")
    if geo is None:
        return None
    try:
        return (float(geo.get("x", 0)), float(geo.get("y", 0)),
                float(geo.get("width", 0)), float(geo.get("height", 0)))
    except (TypeError, ValueError):
        return None


def overlaps(a, b, tol=1.0):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return (ax + aw - tol > bx and bx + bw - tol > ax
            and ay + ah - tol > by and by + bh - tol > ay)


def main(path: str) -> int:
    tree = ET.parse(path)
    problems = 0

    for diagram in tree.getroot().findall("diagram"):
        name = diagram.get("name")
        root = diagram.find("mxGraphModel/root")
        model = diagram.find("mxGraphModel")
        page_w = float(model.get("pageWidth"))
        page_h = float(model.get("pageHeight"))
        cells = list(root.findall("mxCell"))
        ids = [c.get("id") for c in cells]
        by_id = {c.get("id"): c for c in cells}

        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            print(f"[{name}] duplicate ids: {sorted(dupes)}")
            problems += len(dupes)

        for cell in cells:
            parent = cell.get("parent")
            if parent and parent not in by_id:
                print(f"[{name}] cell {cell.get('id')} has missing parent {parent}")
                problems += 1
            for end in ("source", "target"):
                ref = cell.get(end)
                if ref and ref not in by_id:
                    print(f"[{name}] edge {cell.get('id')} has missing {end} '{ref}'")
                    problems += 1

        # geometry checks, per parent, vertices only
        children = defaultdict(list)
        for cell in cells:
            if cell.get("vertex") != "1":
                continue
            r = rect(cell)
            if r is None:
                print(f"[{name}] vertex {cell.get('id')} has no geometry")
                problems += 1
                continue
            children[cell.get("parent")].append((cell.get("id"), r, cell.get("style", "")))

        for parent, kids in children.items():
            if parent == "1":
                limit = (page_w, page_h)
            else:
                pr = rect(by_id[parent]) if parent in by_id else None
                limit = (pr[2], pr[3]) if pr else None
            for ident, r, style in kids:
                if limit and (r[0] < -1 or r[1] < -1
                              or r[0] + r[2] > limit[0] + 1 or r[1] + r[3] > limit[1] + 1):
                    print(f"[{name}] {ident} spills outside parent {parent}: "
                          f"{r} vs {limit}")
                    problems += 1
            for i in range(len(kids)):
                for j in range(i + 1, len(kids)):
                    if overlaps(kids[i][1], kids[j][1], tol=2.0):
                        print(f"[{name}] overlap in parent {parent}: "
                              f"{kids[i][0]} {kids[i][1]} <-> {kids[j][0]} {kids[j][1]}")
                        problems += 1

        # label overflow
        for cell in cells:
            if cell.get("vertex") != "1":
                continue
            style = cell.get("style", "")
            if "swimlane" in style or "text;" in style or "umlActor" in style:
                continue  # lanes carry a side title; actor labels sit outside the shape
            r = rect(cell)
            if not r:
                continue
            need = label_height(cell.get("value", ""), style, r[2])
            if need > r[3] + 6:
                print(f"[{name}] {cell.get('id')} label needs ~{need:.0f}px "
                      f"but the box is {r[3]:.0f}px ({r[2]:.0f} wide)")
                problems += 1

    print(f"{'FAIL' if problems else 'OK'}: {problems} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1
                          else "diagrams/ag-one-safe-end-to-end.drawio"))
