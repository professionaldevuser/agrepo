"""Page 0 - the one-slide executive view. Six steps, one hub, no jargon."""

from __future__ import annotations

import math

import drawio_lib as D

PAGE_W, PAGE_H = 2300, 1560
CX, CY, R = 1150, 760, 400


def build() -> D.Page:
    page = D.Page("Executive view", width=PAGE_W, height=PAGE_H)

    page.text("AG ONE Safe &mdash; what it does", 40, 20, 1500, 40, D.title(30))
    page.text(
        "A compliance tool tells you what is wrong. AG ONE Safe fixes it &mdash; with a human signature on every change "
        "and a way back from every change.",
        40, 66, 2100, 40, D.subtitle(15))

    ring = [
        ("1 &nbsp;Connect", D.UI, [
            "The customer's Microsoft 365 and",
            "Azure tenant is connected once,",
            "with only the permissions the",
            "chosen controls actually need.",
        ]),
        ("2 &nbsp;Measure", D.APP, [
            "Every control in the CIS benchmark",
            "is checked against the live tenant,",
            "read-only, in minutes rather than",
            "in a consulting engagement.",
        ]),
        ("3 &nbsp;Prioritise", D.EVAL, [
            "Gaps come back weighted by risk,",
            "each with a plain-English reason",
            "and the action that closes it &mdash;",
            "a roadmap, not a 200-page report.",
        ]),
        ("4 &nbsp;Approve", D.GATE, [
            "The platform proposes the fix and",
            "shows exactly what it will touch.",
            "A named human signs it. Critical or",
            "destructive changes need two.",
        ]),
        ("5 &nbsp;Fix", D.EXEC, [
            "The change is made inside the",
            "tenant, in the maintenance window,",
            "after the current settings have",
            "been captured as a way back.",
        ]),
        ("6 &nbsp;Prove &amp; reverse", D.PASS, [
            "The control is re-checked and only",
            "then marked fixed. If anything",
            "looks wrong, the captured settings",
            "are put back on request.",
        ]),
    ]

    box_w, box_h = 400, 168
    rx, ry = R * 1.42, R * 1.02
    step_angle = 2 * math.pi / len(ring)
    centres, ids = [], []
    for index, (title, palette, lines) in enumerate(ring):
        angle = -math.pi / 2 + index * step_angle
        cx, cy = CX + rx * math.cos(angle), CY + ry * math.sin(angle)
        centres.append((cx, cy))
        ids.append(page.node(f"ring{index}", D.card(title, lines, line_size=13, title_size=17),
                             int(cx - box_w / 2), int(cy - box_h / 2), box_w, box_h,
                             D.box(palette, fontsize=14), grow=False))

    page.node("hub", D.card("Everything is recorded", [
        "Who asked, what ran, what came back, who",
        "approved it and what changed &mdash; sealed so it",
        "cannot be edited afterwards, and copied into",
        "the customer's own records.",
        "<b>The audit evidence is a by-product of doing",
        "the work, not a separate exercise.</b>",
    ], line_size=13, title_size=17),
        CX - 230, CY - 110, 460, 220, D.box(D.EVAL, fontsize=14), grow=False)

    # the steps are a cycle, so the arrows arc along the ring and the spokes into
    # the hub are straight radials
    arc = ("edgeStyle=none;curved=1;html=1;strokeColor=#3a4149;strokeWidth=3;"
           "endArrow=blockThin;endFill=1;endSize=8;")
    spoke = ("edgeStyle=none;html=1;strokeColor=" + D.C_AUDIT + ";strokeWidth=1.6;"
             "dashed=1;dashPattern=6 4;endArrow=open;endFill=0;")
    for index in range(len(ring)):
        nxt = (index + 1) % len(ring)
        mid_angle = -math.pi / 2 + (index + 0.5) * step_angle
        page.edge(ids[index], ids[nxt], "", arc,
                  waypoints=[(int(CX + rx * 1.2 * math.cos(mid_angle)),
                              int(CY + ry * 1.2 * math.sin(mid_angle)))])
        page.edge(ids[index], "hub", "", spoke)

    page.node("loop_note",
              "<div style='font-size:14px'><b>The loop keeps running.</b> Every re-scan re-checks the whole "
              "benchmark, so a setting that drifts back reopens the same gap instead of being missed.</div>",
              CX - 300, CY + 560, 600, 74, D.note(14))

    left = [
        ("What the customer gets", D.PASS, [
            "&#8226; A CIS benchmark score for Microsoft 365 and Azure, and a NIST CSF v2 view of the same result",
            "&#8226; A ranked list of what to fix, in business language",
            "&#8226; The fixes actually applied, not just recommended",
            "&#8226; Evidence for an auditor produced as the work happens",
            "&#8226; A licence gap raised as a quote instead of a dead end",
        ]),
    ]
    right = [
        ("Why it is safe to let it change a live tenant", D.GATE, [
            "&#8226; Scanning only reads. Nothing is changed without an approval.",
            "&#8226; Every fix is rehearsed before it runs, and the exact script is shown to the approver",
            "&#8226; The settings a fix will change are captured first, so there is always a way back",
            "&#8226; A fix that needs a licence the customer does not own can never run",
            "&#8226; Changes run in the customer's maintenance window, one at a time",
        ]),
    ]
    for title, palette, lines in left:
        page.node("panel_left", D.card(title, lines, line_size=13, title_size=17),
                  40, 190, 500, 0, D.box(palette, fontsize=14))
    for title, palette, lines in right:
        page.node("panel_right", D.card(title, lines, line_size=13, title_size=17),
                  PAGE_W - 540, 190, 500, 0, D.box(palette, fontsize=14))

    page.node("scale", D.card("It scales by adding data, not code", [
        "A control is a row in a database: what to check, how to check it, and what counts as a pass. "
        "Adding a benchmark section, a new cloud service or a customer's own control is a data change.",
        "So the same platform covers 59 controls today and 600 later without a rebuild.",
    ], line_size=13, title_size=17), 40, PAGE_H - 300, 500, 0, D.box(D.INFRA, fontsize=14))

    page.node("demo", D.card("It can be shown without a customer", [
        "The same checks and fixes can run against a simulated tenant whose state really changes, so the "
        "whole loop &mdash; fail, fix, prove, reverse &mdash; is demonstrable in a meeting and testable automatically.",
    ], line_size=13, title_size=17), PAGE_W - 540, PAGE_H - 300, 500, 0, D.box(D.WARN, fontsize=14))

    return page
