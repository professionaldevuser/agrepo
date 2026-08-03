#!/usr/bin/env python3
"""Generate the AG ONE Safe draw.io diagram set.

    python3 diagrams/generate.py [output.drawio]

Produces one multi-page .drawio file. Open it with diagrams.net (web),
draw.io desktop, or the VS Code "Draw.io Integration" extension.
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import drawio_lib as D  # noqa: E402
import page_exec  # noqa: E402
import page_hld  # noqa: E402
import page_flow  # noqa: E402
import page_master  # noqa: E402
import page_assessment  # noqa: E402
import page_remediation  # noqa: E402
import page_executors  # noqa: E402
import page_classes  # noqa: E402
import page_data_model  # noqa: E402
import page_catalog  # noqa: E402
import page_identity  # noqa: E402

BUILDERS = [
    page_exec,
    page_hld,
    page_flow,
    page_master,
    page_assessment,
    page_remediation,
    page_executors,
    page_classes,
    page_data_model,
    page_catalog,
    page_identity,
]


def main() -> int:
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "ag-one-safe-end-to-end.drawio")

    mxfile = D.MxFile()
    for index, module in enumerate(BUILDERS):
        page = module.build()
        page.name = f"{index:02d} - {page.name}"   # numbering follows this list
        mxfile.add(page)
    mxfile.write(out)

    print(f"wrote {out}")
    for index, page in enumerate(mxfile.pages, start=1):
        print(f"  page {index}: {page.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
