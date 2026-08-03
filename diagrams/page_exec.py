"""Page 0 - the one-slide view: marketplace purchase through to a report."""

from __future__ import annotations

import drawio_lib as D

PAGE_W = 2760


def _step_style(fill_stroke, fontsize=13) -> str:
    fill, stroke = fill_stroke
    return (
        "shape=step;perimeter=stepPerimeter;fixedSize=1;size=26;whiteSpace=wrap;html=1;"
        f"fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;"
        f"fontSize={fontsize};spacingLeft=34;spacingRight=16;spacingTop=6;"
    )


def build() -> D.Page:
    page = D.Page("Executive view", width=PAGE_W, height=1700)

    page.text("AG ONE SAFE &mdash; from marketplace to a clean report", 40, 20, 1800, 40,
              D.title(30))
    page.text(
        "A customer buys AG ONE SAFE from the AG ONE Marketplace, connects their own Microsoft tenant, and gets "
        "their CIS/NIST position measured, explained, fixed and evidenced &mdash; with a named human approving anything "
        "the platform changes.",
        40, 68, 2400, 44, D.subtitle(15))

    steps = [
        ("1 &nbsp;Subscribe", D.UI, [
            "The customer picks AG ONE SAFE in the",
            "AG ONE Marketplace and chooses a tier.",
            "The subscription creates their tenant and",
            "the product appears in their AG ONE",
            "dashboard, ready to launch.",
        ]),
        ("2 &nbsp;Onboard", D.INFRA, [
            "Launching the product opens AG ONE SAFE.",
            "The customer's <b>Admin</b> connects their",
            "Entra ID tenant through the connector and",
            "consents to a permission set built only",
            "from the controls their tier includes.",
        ]),
        ("3 &nbsp;Assess", D.APP, [
            "The control library is already in the",
            "platform &mdash; CIS-aligned, NIST-mapped, by",
            "category and by execution type",
            "(PowerShell, Graph API, MCP).",
            "The Admin runs the assessment; every",
            "control in scope for the tier is checked.",
        ]),
        ("4 &nbsp;See what failed, and why", D.EVAL, [
            "Every control comes back <b>Pass</b> or <b>Fail</b>",
            "with the reason in plain English, the",
            "evidence returned by the tenant, and the",
            "action that would close it.",
        ]),
        ("5 &nbsp;Remediate", D.GATE, [
            "<b>Advisory</b> &mdash; the platform's AI writes the",
            "guidance and the exact steps; nothing is",
            "changed.",
            "<b>Agentic</b> &mdash; the AI plans the change, an",
            "<b>Approver</b> signs it, and the platform",
            "applies it with a rollback point held.",
        ]),
        ("6 &nbsp;Report", D.PASS, [
            "A downloadable report: posture by tier and",
            "category, pass/fail per control with the",
            "reason, what was remediated and by whom,",
            "and the CIS to NIST mapping behind it.",
        ]),
    ]

    x, w, gap = 40, 440, 14
    labels = [D.card(t, lines, line_size=12, title_size=16) for t, _, lines in steps]
    step_h = max(D.fit(label, _step_style(D.UI), w) for label in labels)
    ids = []
    for index, ((title, palette, _), label) in enumerate(zip(steps, labels)):
        ids.append(page.node(f"step{index}", label, x + index * (w + gap), 140, w, step_h,
                             _step_style(palette), grow=False))
    for index in range(len(steps) - 1):
        page.edge(ids[index], ids[index + 1], "", D.edge("#3a4149", width=2.4))

    loop_y = 140 + step_h + 70
    page.edge(ids[5], ids[2], "the loop keeps running &mdash; every re-assessment re-checks the whole library, "
                              "so a setting that drifts back reopens the same gap",
              D.edge("#3a4149", width=2.2, dashed=True, fontsize=13,
                     extra="exitX=0.5;exitY=1;exitDx=0;exitDy=0;entryX=0.5;entryY=1;entryDx=0;entryDy=0;"),
              waypoints=[(2340, loop_y), (1140, loop_y)])

    body_y = loop_y + 60

    page.node("tiers", D.card("Three tiers, one platform", [
        "<b>Tier 1</b> &nbsp;assess and report: the control library, assessment on demand, pass/fail with reasons, "
        "and the downloadable report.",
        "<b>Tier 2</b> &nbsp;adds <b>advisory remediation</b>: AI-written guidance and exact steps for every failed "
        "control, plus scheduled re-assessment.",
        "<b>Tier 3</b> &nbsp;adds <b>agentic remediation</b>: the platform makes the change itself, after an Approver "
        "signs it, with a rollback point and full evidence.",
        "The tier is set by the marketplace subscription and decides which controls and which capabilities are in "
        "scope. Everything runs on one SAFE database, segregated by tenant and by tier.",
    ], line_size=13, title_size=17), 40, body_y, 880, 0, D.box(D.UI, fontsize=13))

    page.node("roles", D.card("Two roles, and what each can do", [
        "<b>Admin</b> &nbsp;connects the tenant and consents, loads the control scope for the tier, "
        "<b>runs the assessment</b>, reads the results, requests advisory or agentic remediation, and downloads "
        "reports.",
        "<b>Approver</b> &nbsp;the human in the loop. Reviews what an agentic fix will change and signs it &mdash; or "
        "rejects it. No agentic change reaches the tenant without that signature, and a critical or destructive "
        "change needs two different approvers.",
        "<hr size='1'/>An Admin cannot approve their own agentic remediation, which is what keeps the assessment "
        "and the change separate.",
    ], line_size=13, title_size=17), 950, body_y, 880, 0, D.box(D.GATE, fontsize=13))

    page.node("library", D.card("The control library is the asset", [
        "<b>117 controls</b>, held once and reused for every customer: CIS-aligned, mapped to NIST, grouped by "
        "<b>category</b>, and each one carrying its <b>execution type</b> &mdash; PowerShell, Graph API or MCP.",
        "A control is a row in the database: what to check, how to check it, what counts as a pass, and what to do "
        "about a failure. So a new control, a new category, an expanded NIST mapping or a new provider is a data "
        "change, not a rebuild.",
    ], line_size=13, title_size=17), 1860, body_y, 860, 0, D.box(D.INFRA, fontsize=13))

    row1_bottom = max(page.bottom_of(ident) for ident in ("tiers", "roles", "library"))
    second_y = row1_bottom + 40

    page.node("safe", D.card("Why it is safe to let it change a live tenant", [
        "&#8226; Assessment only reads. Advisory remediation writes nothing at all.",
        "&#8226; An agentic change is planned, previewed with everything it will touch, signed by a named Approver, "
        "and only then applied.",
        "&#8226; The settings a fix will change are captured and fingerprinted first, so there is always a way back.",
        "&#8226; A control needing a licence the customer does not own can never execute.",
        "&#8226; Every step &mdash; consent, assessment, advice, approval, change, rollback &mdash; is sealed into an "
        "audit trail that cannot be edited afterwards.",
    ], line_size=13, title_size=17), 40, second_y, 1330, 0, D.box(D.PASS, fontsize=13))

    page.node("ai", D.card("Where the in-house AI is used", [
        "&#8226; <b>Advisory</b> &mdash; it turns a failed control and its evidence into the guidance a customer "
        "engineer can act on: what is wrong, why it matters, and the exact steps or script to fix it.",
        "&#8226; <b>Agentic</b> &mdash; it plans the change, works out what it will touch, and hands the plan to the "
        "Approver.",
        "&#8226; It never executes anything itself. Execution goes through the platform's own connectors, behind the "
        "same approval gates, with the same rollback point and the same audit trail.",
    ], line_size=13, title_size=17), 1400, second_y, 1320, 0, D.box(D.WARN, fontsize=13))

    page.height = max(page.bottom_of(ident) for ident in ("safe", "ai")) + 60
    return page
