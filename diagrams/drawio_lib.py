"""Minimal helper library for emitting uncompressed draw.io (diagrams.net) files.

draw.io reads plain mxGraphModel XML, so nothing here needs the deflate/base64
round trip that the desktop app uses when it saves.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
from typing import Iterable, Sequence

# ---------------------------------------------------------------------------
# palette
# ---------------------------------------------------------------------------

UI = ("#dae8fc", "#6c8ebf")
WORKER = ("#ffe6cc", "#d79b00")
APP = ("#d5e8d4", "#82b366")
EVAL = ("#e1d5e7", "#9673a6")
INFRA = ("#fff2cc", "#d6b656")
EXEC = ("#f8cecc", "#b85450")
DATA = ("#f5f5f5", "#666666")
EXT = ("#d0cee2", "#56517e")
GATE = ("#ffcccc", "#b85450")
NOTE = ("#fff9b2", "#d6b656")
NEUTRAL = ("#ffffff", "#666666")
PASS = ("#d5e8d4", "#82b366")
FAILC = ("#f8cecc", "#b85450")
WARN = ("#ffe6cc", "#d79b00")

LANE_FILLS = {
    "ui": "#eef4fb",
    "web": "#eaf2fd",
    "worker": "#fff4e8",
    "app": "#edf7ec",
    "eval": "#f4effa",
    "infra": "#fffbec",
    "exec": "#fdeeee",
    "data": "#f7f7f7",
    "ext": "#efeef5",
}

# flow colours used to keep the cross-layer edges of the master page readable
C_SCAN = "#1f6fbf"
C_REMED = "#b85450"
C_CATALOG = "#a67c00"
C_AUDIT = "#7b4fa8"
C_SECRET = "#606060"
C_EXT = "#2d7d33"
C_UI = "#3b6ea5"


# ---------------------------------------------------------------------------
# style builders
# ---------------------------------------------------------------------------


def box(fill_stroke, align="left", valign="top", rounded=1, dashed=False,
        fontsize=11, extra="") -> str:
    fill, stroke = fill_stroke
    style = (
        f"rounded={rounded};whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};"
        f"align={align};verticalAlign={valign};spacingLeft=8;spacingRight=8;spacingTop=2;"
        f"spacingBottom=2;fontSize={fontsize};arcSize=6;"
    )
    if dashed:
        style += "dashed=1;dashPattern=6 4;"
    return style + extra


def lane(kind: str, fontsize=13) -> str:
    fill = LANE_FILLS[kind]
    return (
        "swimlane;html=1;horizontal=0;startSize=34;whiteSpace=wrap;rounded=0;"
        f"fillColor={fill};strokeColor=#9aa4ae;swimlaneFillColor=none;fontSize={fontsize};"
        "fontStyle=1;fontColor=#3a4149;verticalAlign=middle;align=center;"
        "swimlaneLine=1;"
    )


def group(title_fill="#ffffff", stroke="#9aa4ae", fontsize=12, dashed=True) -> str:
    style = (
        "swimlane;html=1;startSize=28;whiteSpace=wrap;rounded=1;arcSize=4;"
        f"fillColor={title_fill};strokeColor={stroke};fontSize={fontsize};fontStyle=1;"
        "swimlaneFillColor=none;verticalAlign=middle;align=center;"
    )
    if dashed:
        style += "dashed=1;dashPattern=8 4;"
    return style


def actor(fontsize=11) -> str:
    return (
        "shape=umlActor;verticalLabelPosition=bottom;verticalAlign=top;html=1;"
        f"outlineConnect=0;fontSize={fontsize};labelPosition=center;align=center;"
        "strokeColor=#3a4149;"
    )


def store(fill_stroke=DATA, fontsize=11) -> str:
    fill, stroke = fill_stroke
    return (
        "shape=cylinder3;boundedLbl=1;backgroundOutline=1;size=12;whiteSpace=wrap;html=1;"
        f"fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;fontSize={fontsize};"
        "spacingLeft=8;spacingTop=6;spacingRight=6;"
    )


def document(fill_stroke=DATA, fontsize=11) -> str:
    fill, stroke = fill_stroke
    return (
        "shape=note;whiteSpace=wrap;html=1;size=14;darkOpacity=0.05;"
        f"fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;fontSize={fontsize};"
        "spacingLeft=6;spacingTop=2;"
    )


def note(fontsize=10) -> str:
    fill, stroke = NOTE
    return (
        "shape=note;whiteSpace=wrap;html=1;size=16;darkOpacity=0.05;"
        f"fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;fontSize={fontsize};"
        "spacingLeft=6;spacingTop=2;shadow=0;"
    )


def decision(fontsize=10, fill_stroke=GATE) -> str:
    """Branch node.

    A wide rhombus wastes most of its area, so a fixed-size hexagon is used
    instead: it still reads as a fork, and the question fits inside the shape.
    """
    fill, stroke = fill_stroke
    return (
        "shape=hexagon;perimeter=hexagonPerimeter2;fixedSize=1;size=22;"
        "whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
        f"fillColor={fill};strokeColor={stroke};fontSize={fontsize};fontStyle=1;"
    )


def terminator(fill_stroke=NEUTRAL, fontsize=11) -> str:
    fill, stroke = fill_stroke
    return (
        "rounded=1;arcSize=50;whiteSpace=wrap;html=1;align=center;verticalAlign=middle;"
        f"fillColor={fill};strokeColor={stroke};fontSize={fontsize};fontStyle=1;"
    )


def title(fontsize=22) -> str:
    return (
        f"text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=middle;"
        f"fontSize={fontsize};fontStyle=1;fontColor=#22303c;whiteSpace=wrap;"
    )


def subtitle(fontsize=12) -> str:
    return (
        "text;html=1;strokeColor=none;fillColor=none;align=left;verticalAlign=top;"
        f"fontSize={fontsize};fontColor=#55606b;whiteSpace=wrap;"
    )


def edge(color=C_SCAN, dashed=False, fontsize=10, start_arrow=False, width=1.6,
         rounded=1, extra="") -> str:
    style = (
        f"edgeStyle=orthogonalEdgeStyle;rounded={rounded};html=1;jumpStyle=arc;jumpSize=8;"
        f"strokeColor={color};strokeWidth={width};fontSize={fontsize};fontColor={color};"
        "labelBackgroundColor=#ffffff;endArrow=blockThin;endFill=1;exitPerimeter=1;"
        "entryPerimeter=1;"
    )
    if dashed:
        style += "dashed=1;dashPattern=6 4;"
    if start_arrow:
        style += "startArrow=blockThin;startFill=1;"
    return style + extra


def erd_edge(color="#3a4149", fontsize=10, start="ERone", end="ERmany") -> str:
    return (
        f"edgeStyle=entityRelationEdgeStyle;rounded=1;html=1;strokeColor={color};"
        f"strokeWidth=1.4;fontSize={fontsize};labelBackgroundColor=#ffffff;"
        f"startArrow={start};startFill=0;endArrow={end};endFill=0;jumpStyle=arc;jumpSize=8;"
    )


# ---------------------------------------------------------------------------
# label builders
# ---------------------------------------------------------------------------

_MONO = "font-family:Courier New,monospace"


def card(title_text: str, lines: Sequence[str] = (), sub: str | None = None,
         line_size: int = 10, mono_lines: bool = False, title_size: int = 12) -> str:
    """Header + rule + bullet/method list, as HTML for an mxCell value."""
    html = [f"<div style='font-size:{title_size}px'><b>{title_text}</b></div>"]
    if sub:
        html.append(f"<div style='font-size:9px;color:#5b6570'>{sub}</div>")
    if lines:
        html.append("<hr size='1' style='margin:3px 0 3px 0;border-color:#b6bec6'/>")
        style = f"font-size:{line_size}px;line-height:132%" + (f";{_MONO}" if mono_lines else "")
        body = "<br/>".join(lines)
        html.append(f"<div style='{style}'>{body}</div>")
    return "".join(html)


def mono(text: str) -> str:
    return f"<span style='{_MONO}'>{text}</span>"


def small(text: str, color="#5b6570", size=9) -> str:
    return f"<span style='font-size:{size}px;color:{color}'>{text}</span>"


def bullets(items: Iterable[str], marker="&#8226; ") -> list[str]:
    return [f"{marker}{i}" for i in items]


def steps(items: Iterable[str], start: int = 1) -> list[str]:
    return [f"<b>{i + start}.</b> {t}" for i, t in enumerate(items)]


def card_height(n_lines: int, header_lines: int = 1, line_px: int = 14,
                base: int = 30) -> int:
    return base + header_lines * 14 + n_lines * line_px


# ---------------------------------------------------------------------------
# label measurement (approximate, used to size boxes and to catch overflow)
# ---------------------------------------------------------------------------

import html as _html  # noqa: E402
import math as _math  # noqa: E402
import re as _re  # noqa: E402

_TAG = _re.compile(r"<[^>]+>")
_FONT_IN_STYLE = _re.compile(r"fontSize=(\d+)")
_FONT_IN_DIV = _re.compile(r"font-size:(\d+)px")


def label_height(value: str, style: str, width: float) -> float:
    """Rough rendered height of an HTML label. Deliberately pessimistic."""
    if not value:
        return 0.0
    match = _FONT_IN_STYLE.search(style)
    base_size = int(match.group(1)) if match else 12
    usable = max(40.0, width - 18)
    parts = _re.split(r"<hr[^>]*>", value)

    def block(chunk: str, default_size: int) -> float:
        if not chunk.strip():
            return 0.0
        sizes = _FONT_IN_DIV.findall(chunk)
        size = int(sizes[0]) if sizes else default_size
        total = 0.0
        for line in _re.split(r"<br\s*/?>", chunk):
            text = _html.unescape(_TAG.sub("", line)).replace("\u00a0", " ")
            char_w = size * (0.62 if "Courier" in line else 0.52)
            rows = max(1, _math.ceil(len(text) * char_w / usable)) if text else 1
            total += rows * size * 1.42
        return total

    height = sum(block(part, base_size) for part in parts)
    return height + 10 * (len(parts) - 1) + 14


def fit(value: str, style: str, width: float, minimum: float = 0) -> int:
    """Height that will hold the label, rounded up to a tidy multiple."""
    needed = max(minimum, label_height(value, style, width))
    return int(_math.ceil(needed / 2.0) * 2)


# ---------------------------------------------------------------------------
# model
# ---------------------------------------------------------------------------


class Page:
    def __init__(self, name: str, width: int = 1600, height: int = 1200,
                 background: str = "#ffffff"):
        self.name = name
        self.width = width
        self.height = height
        self.background = background
        self._cells: list[ET.Element] = []
        self._auto = 0

    # -- internals ---------------------------------------------------------
    def _next_id(self, prefix: str) -> str:
        self._auto += 1
        return f"{prefix}{self._auto}"

    def _geometry(self, parent: ET.Element, x, y, w, h, relative=False):
        geo = ET.SubElement(parent, "mxGeometry")
        if relative:
            geo.set("relative", "1")
        for key, value in (("x", x), ("y", y), ("width", w), ("height", h)):
            if value is not None:
                geo.set(key, str(value))
        geo.set("as", "geometry")
        return geo

    # -- public API --------------------------------------------------------
    def node(self, ident: str | None, label: str, x: int, y: int, w: int, h: int,
             style: str, parent: str = "1", grow: bool = True) -> str:
        ident = ident or self._next_id("n")
        if grow and label and not any(t in style for t in ("swimlane", "umlActor", "text;")):
            h = max(h, fit(label, style, w))
        cell = ET.Element("mxCell", {
            "id": ident,
            "value": label,
            "style": style,
            "vertex": "1",
            "parent": parent,
        })
        self._geometry(cell, x, y, w, h)
        self._cells.append(cell)
        return ident

    def flow_node(self, ident: str | None, label: str, x: int, stack: "Stack",
                  w: int, style: str, parent: str = "1") -> str:
        """Place a self-sizing card at the stack's cursor and advance it."""
        h = fit(label, style, w)
        return self.node(ident, label, x, stack.take(h), w, h, style, parent)

    def lane(self, ident: str, label: str, x: int, y: int, w: int, h: int,
             style: str, parent: str = "1") -> str:
        return self.node(ident, label, x, y, w, h, style, parent)

    def bottom_of(self, ident: str) -> int:
        """y + height of a placed cell, so the next row can start under it."""
        for cell in self._cells:
            if cell.get("id") == ident:
                geo = cell.find("mxGeometry")
                return int(float(geo.get("y", 0)) + float(geo.get("height", 0)))
        raise KeyError(ident)

    def resize(self, ident: str, w: int | None = None, h: int | None = None) -> None:
        """Adjust a cell after its children have been placed (used for groups)."""
        for cell in self._cells:
            if cell.get("id") == ident:
                geo = cell.find("mxGeometry")
                if w is not None:
                    geo.set("width", str(w))
                if h is not None:
                    geo.set("height", str(h))
                return
        raise KeyError(ident)

    def edge(self, source: str, target: str, label: str = "", style: str | None = None,
             ident: str | None = None, parent: str = "1",
             waypoints: Sequence[tuple[int, int]] = (),
             label_offset: tuple[int, int] | None = None) -> str:
        ident = ident or self._next_id("e")
        cell = ET.Element("mxCell", {
            "id": ident,
            "value": label,
            "style": style or edge(),
            "edge": "1",
            "parent": parent,
            "source": source,
            "target": target,
        })
        geo = self._geometry(cell, None, None, None, None, relative=True)
        if waypoints:
            array = ET.SubElement(geo, "Array", {"as": "points"})
            for px, py in waypoints:
                ET.SubElement(array, "mxPoint", {"x": str(px), "y": str(py)})
        if label_offset:
            ET.SubElement(geo, "mxPoint", {
                "x": str(label_offset[0]),
                "y": str(label_offset[1]),
                "as": "offset",
            })
        self._cells.append(cell)
        return ident

    def text(self, label: str, x: int, y: int, w: int, h: int, style: str | None = None,
             parent: str = "1") -> str:
        return self.node(None, label, x, y, w, h, style or subtitle(), parent)

    def to_element(self) -> ET.Element:
        diagram = ET.Element("diagram", {
            "id": self.name.replace(" ", "-").replace("·", "-")[:60] or "page",
            "name": self.name,
        })
        model = ET.SubElement(diagram, "mxGraphModel", {
            "dx": "2000",
            "dy": "1200",
            "grid": "0",
            "gridSize": "10",
            "guides": "1",
            "tooltips": "1",
            "connect": "1",
            "arrows": "1",
            "fold": "1",
            "page": "1",
            "pageScale": "1",
            "pageWidth": str(self.width),
            "pageHeight": str(self.height),
            "background": self.background,
            "math": "0",
            "shadow": "0",
        })
        root = ET.SubElement(model, "root")
        ET.SubElement(root, "mxCell", {"id": "0"})
        ET.SubElement(root, "mxCell", {"id": "1", "parent": "0"})
        for cell in self._cells:
            root.append(cell)
        return diagram


class MxFile:
    def __init__(self, host: str = "app.diagrams.net", version: str = "24.7.17"):
        self.host = host
        self.version = version
        self.pages: list[Page] = []

    def add(self, page: Page) -> Page:
        self.pages.append(page)
        return page

    def write(self, path: str) -> None:
        root = ET.Element("mxfile", {
            "host": self.host,
            "modified": "2026-01-01T00:00:00.000Z",
            "agent": "AG ONE Safe diagram generator",
            "version": self.version,
            "type": "device",
            "pages": str(len(self.pages)),
        })
        for page in self.pages:
            root.append(page.to_element())
        tree = ET.ElementTree(root)
        ET.indent(tree, space="  ")
        tree.write(path, encoding="utf-8", xml_declaration=True)


# ---------------------------------------------------------------------------
# layout helpers
# ---------------------------------------------------------------------------


class Row:
    """Places boxes left to right with a fixed gap, tracking the cursor."""

    def __init__(self, x: int, y: int, gap: int = 24):
        self.x = x
        self.y = y
        self.gap = gap

    def take(self, w: int) -> int:
        x = self.x
        self.x += w + self.gap
        return x

    def skip(self, dx: int) -> None:
        self.x += dx


class Stack:
    """Places boxes top to bottom with a fixed gap, tracking the cursor."""

    def __init__(self, y: int, gap: int = 30):
        self.y = y
        self.gap = gap

    def take(self, h: int) -> int:
        y = self.y
        self.y += h + self.gap
        return y

    def skip(self, dy: int) -> None:
        self.y += dy


def legend(page: Page, x: int, y: int, entries: Sequence[tuple[str, str]],
           w: int = 300, title_text: str = "Legend", cols: int = 1,
           row_h: int = 22) -> str:
    """Colour-swatch legend. entries = [(colour, label), ...]"""
    rows = (len(entries) + cols - 1) // cols
    h = 34 + rows * row_h + 8
    container = page.node(None, f"<b>{title_text}</b>", x, y, w, h,
                          group("#ffffff", "#9aa4ae", 11, dashed=False))
    col_w = (w - 20) // cols
    for index, (colour, label) in enumerate(entries):
        col = index % cols
        row = index // cols
        cx = 10 + col * col_w
        cy = 34 + row * row_h
        page.node(None, "", cx, cy + 5, 26, 4,
                  f"fillColor={colour};strokeColor={colour};html=1;", parent=container)
        page.node(None, f"<span style='font-size:10px'>{label}</span>", cx + 32, cy,
                  col_w - 40, 16, subtitle(10), parent=container)
    return container
