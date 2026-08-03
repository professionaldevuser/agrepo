"""Page 0 - high-level design: how AG ONE Safe works, on one canvas.

Deliberately no method names, no columns and no request descriptors. This page
answers "what is it, what does it talk to, and how does a gap become a verified
fix"; every other page in the file answers "how, exactly".
"""

from __future__ import annotations

import drawio_lib as D

PAGE_W, PAGE_H = 2600, 1780


def _step_style(fill_stroke, fontsize=12) -> str:
    fill, stroke = fill_stroke
    return (
        "shape=step;perimeter=stepPerimeter;fixedSize=1;size=22;whiteSpace=wrap;html=1;"
        f"fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;"
        f"fontSize={fontsize};spacingLeft=28;spacingRight=14;spacingTop=4;"
    )


def build() -> D.Page:
    page = D.Page("00 - How it works (HLD)", width=PAGE_W, height=PAGE_H)

    page.text("AG ONE Safe &mdash; how it works", 40, 18, 1400, 38, D.title(26))
    page.text(
        "Traditional GRC tooling stops at a report. AG ONE Safe closes the loop: it measures a customer tenant against the "
        "CIS benchmarks, turns the gaps into a prioritised roadmap, plans the fix, gets a human to sign it, applies it inside "
        "the tenant, and proves it worked &mdash; with a rollback point taken before every change.",
        40, 58, 2200, 52, D.subtitle(13))

    # ------------------------------------------------------------ the loop
    page.text("The loop", 40, 126, 400, 24, D.subtitle(15))

    steps = [
        ("1 &nbsp;Onboard the tenant", D.UI, [
            "Admin consent, scoped to the",
            "controls that are switched on",
            "Credential goes to Key Vault",
        ]),
        ("2 &nbsp;Baseline scan", D.APP, [
            "Every enabled CIS control is",
            "checked, read-only, in parallel",
            "Minutes, not days",
        ]),
        ("3 &nbsp;Gap analysis + roadmap", D.APP, [
            "Severity-weighted posture score",
            "Each gap carries a plain-English",
            "reason and the required action",
        ]),
        ("4 &nbsp;Plan + blast radius", D.WORKER, [
            "The agent writes the fix and",
            "shows what it will touch",
            "Rehearsed first, nothing written",
        ]),
        ("5 &nbsp;Human approval", D.GATE, [
            "One signature, or two distinct",
            "approvers for a critical or",
            "destructive change",
        ]),
        ("6 &nbsp;Fix applied in the tenant", D.EXEC, [
            "Current state snapshotted and",
            "hashed <u>before</u> the change",
            "Inside the maintenance window",
        ]),
        ("7 &nbsp;Verification re-scan", D.PASS, [
            "The tenant decides, not the",
            "agent: the control is re-checked",
            "and only then marked verified",
        ]),
        ("8 &nbsp;Rollback if needed", D.WARN, [
            "The snapshot is replayed through",
            "the same connector, and refused",
            "if the state has drifted since",
        ]),
    ]

    x, w, gap = 40, 300, 12
    labels = [D.card(title, lines, line_size=11, title_size=13) for title, _, lines in steps]
    step_h = max(D.fit(label, _step_style(D.UI), w) for label in labels)
    ids = []
    for index, ((title, palette, _), label) in enumerate(zip(steps, labels)):
        ids.append(page.node(f"step{index}", label, x + index * (w + gap), 156, w, step_h,
                             _step_style(palette), grow=False))

    audit_y = 156 + step_h + 52
    page.node("audit_bar", D.card(
        "Every step above writes to the same append-only, hash-chained audit log",
        ["Who did it, what ran, what it returned, who approved it &mdash; each entry sealed with the SHA-256 of the one before it, "
         "and mirrored into the customer's own immutable log. <b>The compliance evidence is a by-product of doing the work, "
         "not a separate exercise.</b>"],
        line_size=12, title_size=14),
        40, audit_y, 8 * w + 7 * gap, 96, D.box(D.EVAL, fontsize=12))
    bar_w = 8 * w + 7 * gap
    for index, ident in enumerate(ids):
        # drop straight into the bar under its own step, rather than all eight
        # arrows converging on the bar's midpoint
        entry_x = round((index * (w + gap) + w / 2) / bar_w, 3)
        page.edge(ident, "audit_bar", "", D.edge(
            D.C_AUDIT, dashed=True, width=1.2,
            extra="exitX=0.5;exitY=1;exitDx=0;exitDy=0;"
                  f"entryX={entry_x};entryY=0;entryDx=0;entryDy=0;"
                  "endArrow=open;endFill=0;"))

    # ------------------------------------------------------- container view
    top = audit_y + 150
    page.text("The pieces", 40, top - 34, 400, 24, D.subtitle(15))

    people = page.node("people", "People", 40, top, 360, 300,
                       D.group("#ffffff", "#6c8ebf", 13))
    page.node("a_ciso", "CISO", 56, 56, 34, 62, D.actor(12), parent=people)
    page.node("a_eng", "Engineer", 163, 56, 34, 62, D.actor(12), parent=people)
    page.node("a_aud", "Auditor", 270, 56, 34, 62, D.actor(12), parent=people)
    page.node("people_note",
              "<div style='font-size:11px;line-height:136%'>The <b>engineer</b> onboards tenants, runs scans and "
              "plans fixes. The <b>CISO</b> signs a fix and can order a rollback. The <b>auditor</b> reads the "
              "evidence and can verify the log, and can do nothing else.<br/>One deployment serves every customer "
              "tenant, and the role is enforced on every screen.</div>",
              20, 156, 320, 128, D.note(11), parent=people)

    plat = page.node("platform",
                     "AG ONE Safe platform &nbsp;&mdash;&nbsp; ASP.NET Core 8, one multi-tenant deployment",
                     440, top, 1400, 620, D.group("#ffffff", "#82b366", 14))

    def inner(ident, title, lines, lx, ly, lw, lh, palette):
        return page.node(ident, D.card(title, lines, line_size=11, title_size=13),
                         lx, ly, lw, lh, D.box(palette, fontsize=12), parent=plat)

    inner("p_web", "Web UI + API", [
        "Where a scan is started, a gap is read,",
        "a fix is planned and an approval is signed.",
        "Role-gated, and it never writes to a",
        "customer tenant itself.",
    ], 24, 52, 430, 130, D.UI)

    inner("p_engine", "Scan engine", [
        "Runs each control's own check, applies that",
        "control's own pass/fail rules, and records the",
        "verdict with a written reason.",
        "<b>It knows nothing about any specific control</b> &mdash;",
        "which is why the 600th control is an insert.",
    ], 24, 212, 430, 160, D.APP)

    inner("p_agent", "Remediation agent + safety gates", [
        "Writes the fix, previews what it will touch,",
        "decides how many approvals it needs, takes a",
        "rollback point, applies the change, re-scans to",
        "prove it, and rolls back on request.",
        "Rules-based today; an AI planner can replace it",
        "behind the same gates.",
    ], 24, 402, 430, 175, D.WORKER)

    inner("p_catalog", "Control catalog &mdash; data, not code", [
        "One row per CIS control: the benchmark metadata,",
        "the auditor's verbatim wording, the check to run,",
        "and the rules that turn the answer into pass or fail.",
        "Ships with 59 curated controls; the customer's",
        "workbook imports the rest of the inventory.",
    ], 484, 52, 430, 160, D.INFRA)

    inner("p_exec", "Connectors to the tenant", [
        "PowerShell (Exchange Online, Teams, SharePoint),",
        "Microsoft Graph, Azure Resource Manager,",
        "Azure Resource Graph, partner APIs, and",
        "\"manual\" for what cannot be automated yet.",
        "Supporting a new one is a single class.",
    ], 484, 242, 430, 160, D.EXEC)

    inner("p_workers", "Background workers", [
        "Scans run off the request, so a 500-control",
        "baseline finishes in about a minute of wall time.",
        "Batched fixes wait for the tenant's",
        "maintenance window and run task by task.",
    ], 484, 432, 430, 145, D.WORKER)

    inner("p_report", "Posture, roadmap + evidence", [
        "Severity-weighted score rather than a control",
        "count, gap analysis a CISO can read, CIS &rarr; NIST",
        "CSF v2 coverage, and exportable evidence per",
        "control: the outcome, the reason, and the exact",
        "command that produced it.",
    ], 944, 52, 430, 160, D.EVAL)

    inner("p_sim", "Simulated tenant", [
        "The same catalog checks and fixes can run",
        "against a per-tenant state file instead of a real",
        "customer, and that state really changes.",
        "So the whole loop &mdash; fail, fix, verify, roll back &mdash;",
        "is demonstrable in a sales meeting and testable",
        "in CI, with no customer tenant involved.",
    ], 944, 242, 430, 175, D.WARN)

    inner("p_audit", "Audit chain", [
        "Append-only, hash-chained, verifiable, and",
        "mirrored into the customer's own log.",
    ], 944, 442, 430, 90, D.EVAL)

    stores_y = top + 660
    page.node("sql", D.card("Platform database", [
        "Controls, scan results, gaps, tasks,",
        "approvals, rollback points, audit chain",
    ], line_size=11, title_size=13), 440, stores_y, 620, 110, D.store(D.DATA, 12))
    page.node("kv", D.card("Azure Key Vault", [
        "Tenant credentials. The database holds",
        "only a reference, never the secret.",
    ], line_size=11, title_size=13), 1100, stores_y, 480, 110, D.store(D.DATA, 12))
    page.node("stores_note",
              "<div style='font-size:11px;line-height:136%'>Runs on SQL Server, or on a file database for a "
              "self-contained demo.</div>",
              1620, stores_y, 220, 110, D.note(11))

    tenant = page.node("tenant", "Customer tenant", 1880, top, 680, 730,
                       D.group("#ffffff", "#56517e", 14))

    def ext(ident, title, lines, ly, lh):
        return page.node(ident, D.card(title, lines, line_size=11, title_size=13),
                         24, ly, 632, lh, D.box(D.EXT, fontsize=12), parent=tenant)

    ext("t_m365", "Microsoft 365", [
        "Exchange Online, Teams, SharePoint, Entra ID,",
        "Defender &mdash; the settings the CIS benchmark covers",
    ], 52, 90)
    ext("t_azure", "Azure subscriptions", [
        "Reached through Azure Lighthouse with a",
        "purpose-built role that covers only the resource",
        "types the catalog actually touches",
    ], 172, 105)
    ext("t_consent", "Entra ID consent", [
        "One app registration, consented per customer.",
        "The permission ask is built from the controls that",
        "are switched on, so turning a section off shrinks it.",
    ], 307, 105)
    ext("t_purview", "Purview audit log", [
        "Receives a mirror of every audit entry, so the",
        "evidence outlives the platform and can be checked",
        "by someone who does not trust the platform",
    ], 442, 105)
    ext("t_licence", "Licences", [
        "A control that needs an SKU the tenant does not own",
        "can never execute. It becomes a quote through Pax8",
        "and stays visible as a commercial action, not a",
        "failed technical task.",
    ], 577, 120)

    # ------------------------------------------------------------- edges
    # Inside the platform the wiring is obvious from the boxes, so those arrows
    # stay unlabelled and run in the 30 px channels between the three columns.
    # Only the arrows that cross a boundary - people, tenant, stores - carry text.
    def wire(colour, dashed=False, size=11, width=2.2, extra=""):
        return D.edge(colour, dashed=dashed, width=width, fontsize=size, extra=extra)

    def ports(ex, ey, nx, ny):
        return (f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")

    left_margin, mid_channel, right_channel = 452, 909, 929
    outside_left, tenant_margin = 420, 1892
    top_band, row_band, below_row2 = top + 40, top + 227, top + 600

    page.edge("people", "p_web", "", 
              D.edge(D.C_UI, width=2.2, fontsize=12, extra=ports(1, 0.35, 0, 0.5)))

    page.edge("p_web", "p_engine", "", wire(D.C_SCAN, extra=ports(0.5, 1, 0.5, 0)))
    page.edge("p_web", "p_agent", "", wire(D.C_REMED, extra=ports(0, 0.7, 0, 0.5)),
              waypoints=[(left_margin, top + 160)])
    page.edge("p_engine", "p_catalog", "", wire(D.C_SCAN, extra=ports(1, 0.3, 0, 0.7)),
              waypoints=[(mid_channel, top + 260)])
    page.edge("p_engine", "p_exec", "", wire(D.C_SCAN, extra=ports(1, 0.75, 0, 0.35)))
    page.edge("p_agent", "p_exec", "", wire(D.C_REMED, extra=ports(1, 0.2, 0.3, 1)),
              waypoints=[(mid_channel, top + 440)])
    page.edge("p_workers", "p_engine", "", wire("#d79b00", dashed=True,
                                                extra=ports(0, 0.5, 0.75, 1)),
              waypoints=[(mid_channel, top + 505)])
    page.edge("p_exec", "p_sim", "", wire(D.C_EXT, dashed=True, extra=ports(1, 0.5, 0, 0.5)))

    page.edge("p_exec", "tenant", "read-only checks, then &mdash; once signed &mdash; the change",
              D.edge(D.C_EXT, width=2.6, fontsize=12, extra=ports(1, 0.05, 0, 0.22)),
              waypoints=[(right_channel, row_band), (tenant_margin, row_band)])
    page.edge("p_audit", "t_purview", "mirror of the evidence",
              D.edge(D.C_AUDIT, width=2.2, fontsize=12, extra=ports(1, 0.5, 0, 0.5)))
    page.edge("p_agent", "t_licence", "licence gap &rarr; a quote, not a failure",
              D.edge(D.C_CATALOG, width=2.2, fontsize=12, extra=ports(0.9, 1, 0, 0.5)),
              waypoints=[(1420, below_row2), (tenant_margin, below_row2)])
    page.edge("p_web", "t_consent", "onboarding and the consent script",
              D.edge(D.C_UI, dashed=True, width=2.0, fontsize=12, extra=ports(0.5, 0, 0, 0.5)),
              waypoints=[(700, top_band), (tenant_margin, top_band)])

    page.edge("p_engine", "sql", "scan results, gaps, approvals, rollback points",
              D.edge(D.C_SECRET, dashed=True, width=2.0, fontsize=12,
                     extra=ports(0, 0.5, 0, 0.5)),
              waypoints=[(outside_left, top + 292), (outside_left, stores_y + 55)])
    page.edge("p_exec", "kv", "credential fetched per run, never stored here",
              D.edge(D.C_SECRET, dashed=True, width=2.0, fontsize=12,
                     extra=ports(1, 0.9, 0.5, 0)),
              waypoints=[(right_channel, top + 386), (right_channel, stores_y - 30),
                         (1340, stores_y - 30)],
              label_offset=(180, 118))

    # ------------------------------------------------------- why it works
    why_y = stores_y + 160
    page.text("Why it can be trusted with a customer tenant", 40, why_y - 34, 900, 24,
              D.subtitle(15))

    cards = [
        ("Controls are data, not code", D.INFRA, [
            "A control is a row: its benchmark metadata, the auditor's wording, the check to run and the rules that "
            "decide pass or fail.",
            "So a new benchmark, a new section or a customer's own control is a data change &mdash; not a release. "
            "The engine, the gates and the screens do not change.",
        ]),
        ("Nothing reaches a tenant without a gate", D.GATE, [
            "The first fix on any tenant always stops for a human. Medium and above needs a signature; critical or "
            "destructive needs two <u>different</u> people; a wide-reaching change adds another.",
            "A missing licence blocks a fix even when it is approved, and every change is rehearsed before it runs.",
        ]),
        ("Every change is reversible on purpose", D.PASS, [
            "The exact settings a fix will change are re-read and hashed immediately before the change, then stored "
            "as the rollback point.",
            "A rollback replays them through the same connector, and refuses to run if something else has moved the "
            "setting since &mdash; and where a change genuinely cannot be undone, the approver is told up front.",
        ]),
        ("The evidence is the work", D.EVAL, [
            "Scan results are written once and never edited. A gap keeps its history across re-scans, so the same "
            "finding reopens on a regression instead of becoming a duplicate.",
            "Every step is sealed into a hash chain that can be verified and is mirrored into the customer's own "
            "immutable log.",
        ]),
    ]
    cw, card_h = 620, 0
    for index, (title, palette, lines) in enumerate(cards):
        label = D.card(title, lines, line_size=12, title_size=14)
        style = D.box(palette, fontsize=12)
        card_h = max(card_h, D.fit(label, style, cw))
        page.node(None, label, 40 + index * (cw + 20), why_y, cw, card_h, style,
                  grow=False)

    footer_y = why_y + card_h + 34
    page.text(
        "Standards: CIS Benchmarks for Microsoft 365 and Azure, mapped to NIST CSF v2. &nbsp;&bull;&nbsp; "
        "For the detail behind any box on this page, carry on to the next pages: the end-to-end low-level view, the scan and "
        "remediation flows, the connectors, the type map, the data model, catalog authoring, and identity and audit.",
        40, footer_y, 2400, 44, D.subtitle(12))
    page.height = footer_y + 84

    return page
