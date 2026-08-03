#!/usr/bin/env python3
"""Build a compact Word reference document for pandoc.

Pandoc's default reference document is set for generous, report-style spacing,
which pushes this document well past its six-page limit. This script takes that
default and tightens the page margins, the body and table type sizes and the
paragraph spacing, then saves it as reference.docx for docs/build.sh to use.

    python3 docs/make_reference.py
"""

from __future__ import annotations

import os
import subprocess
import sys

from docx import Document
from docx.enum.text import WD_LINE_SPACING
from docx.shared import Inches, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCE = os.path.join(HERE, "reference.docx")

# style name -> (size in points, space before, space after, bold)
STYLES = {
    "Normal": (10, 0, 2, None),
    "Body Text": (10, 0, 2, None),
    "First Paragraph": (10, 0, 2, None),
    "Compact": (10, 0, 1, None),
    "Block Text": (10, 2, 3, None),
    "Title": (18, 0, 3, True),
    "Subtitle": (10, 0, 8, None),
    "Heading 1": (13, 8, 3, True),
    "Heading 2": (11, 6, 2, True),
    "Heading 3": (10, 5, 2, True),
    "Image Caption": (9, 2, 8, None),
    "Table Caption": (9, 2, 4, None),
    "Author": (10, 0, 2, None),
    "Date": (10, 0, 6, None),
}

TABLE_STYLES = ("Table", "Table Caption", "Compact")


def main() -> int:
    default = subprocess.run(
        ["pandoc", "--print-default-data-file", "reference.docx"],
        check=True, capture_output=True).stdout
    tmp = os.path.join(HERE, ".reference-default.docx")
    with open(tmp, "wb") as handle:
        handle.write(default)

    document = Document(tmp)

    for section in document.sections:
        section.top_margin = Inches(0.65)
        section.bottom_margin = Inches(0.6)
        section.left_margin = Inches(0.7)
        section.right_margin = Inches(0.7)

    for name, (size, before, after, bold) in STYLES.items():
        try:
            style = document.styles[name]
        except KeyError:
            continue
        style.font.size = Pt(size)
        if bold is not None:
            style.font.bold = bold
        fmt = style.paragraph_format
        fmt.space_before = Pt(before)
        fmt.space_after = Pt(after)
        fmt.line_spacing_rule = WD_LINE_SPACING.SINGLE

    # table text can go a little smaller than body text and still read well
    for name in ("Table", "Table Text", "Compact Table"):
        try:
            style = document.styles[name]
        except KeyError:
            continue
        style.font.size = Pt(8.5)
        style.paragraph_format.space_before = Pt(1)
        style.paragraph_format.space_after = Pt(1)

    document.save(REFERENCE)
    os.remove(tmp)
    print(f"wrote {REFERENCE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
