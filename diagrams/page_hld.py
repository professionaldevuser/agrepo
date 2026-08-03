"""Page 1 - high-level design: marketplace, the SAFE deployment, and the tenant."""

from __future__ import annotations

import drawio_lib as D

PAGE_W = 3040


def _step_style(fill_stroke, fontsize=12) -> str:
    fill, stroke = fill_stroke
    return (
        "shape=step;perimeter=stepPerimeter;fixedSize=1;size=22;whiteSpace=wrap;html=1;"
        f"fillColor={fill};strokeColor={stroke};align=left;verticalAlign=top;"
        f"fontSize={fontsize};spacingLeft=28;spacingRight=14;spacingTop=4;"
    )


def build() -> D.Page:
    page = D.Page("How it works (HLD)", width=PAGE_W, height=2200)

    page.text("AG ONE SAFE &mdash; high-level design", 40, 18, 1500, 38, D.title(27))
    page.text(
        "Two deployments, one journey: the <b>AG ONE Marketplace</b> sells the product, creates the tenant and sets the "
        "tier; <b>AG ONE SAFE</b> is a separate app service that onboards the customer's Entra tenant, assesses them "
        "against the shared control library, and remediates &mdash; advisory first, agentic with an Approver's signature. "
        "One SAFE database holds every tenant, segregated by tenant and tier.",
        40, 60, 2500, 60, D.subtitle(13))

    # ------------------------------------------------------------- the loop
    page.text("The journey", 40, 132, 400, 24, D.subtitle(15))

    steps = [
        ("1 &nbsp;Subscribe (Marketplace)", D.UI, [
            "Customer chooses AG ONE SAFE and a tier",
            "Subscription creates the tenant, sets the",
            "entitlement, and lists the product",
        ]),
        ("2 &nbsp;Launch (hand-off)", D.UI, [
            "Launching from AG ONE opens the SAFE app",
            "service, carrying the tenant, the tier and",
            "the signed-in user's role",
        ]),
        ("3 &nbsp;Connect + consent", D.INFRA, [
            "Connector to the customer's Entra ID",
            "Admin consents to a permission set built",
            "from the controls the tier includes",
        ]),
        ("4 &nbsp;Load the control scope", D.INFRA, [
            "Predefined library, already in the database",
            "Filtered by tier; grouped by category;",
            "each control carries its execution type",
        ]),
        ("5 &nbsp;Assess", D.APP, [
            "Each control runs by its type &mdash; PowerShell,",
            "Graph API or MCP &mdash; read-only",
            "Pass / Fail with the reason and the evidence",
        ]),
        ("6 &nbsp;Remediate", D.GATE, [
            "<b>Advisory</b>: AI-written guidance, no change",
            "<b>Agentic</b>: AI plan &rarr; Approver signs &rarr;",
            "applied with a rollback point held",
        ]),
        ("7 &nbsp;Report", D.PASS, [
            "Posture by tier, category and framework",
            "Pass/fail per control with its reason",
            "Downloadable evidence pack",
        ]),
    ]
    x, w, gap = 40, 410, 12
    labels = [D.card(t, lines, line_size=11, title_size=13) for t, _, lines in steps]
    step_h = max(D.fit(label, _step_style(D.UI), w) for label in labels)
    ids = []
    for index, ((title, palette, _), label) in enumerate(zip(steps, labels)):
        ids.append(page.node(f"jn{index}", label, x + index * (w + gap), 162, w, step_h,
                             _step_style(palette), grow=False))
    for index in range(len(steps) - 1):
        page.edge(ids[index], ids[index + 1], "", D.edge("#3a4149", width=2.0))

    audit_y = 162 + step_h + 46
    page.node("audit_bar", D.card(
        "Every step above writes to the same append-only, hash-chained audit trail",
        ["Who did it, what ran, what came back, who approved it, what changed and what was restored &mdash; each entry "
         "sealed with the fingerprint of the one before it. <b>The evidence in the report is a by-product of doing the "
         "work, not a separate exercise.</b>"],
        line_size=12, title_size=14),
        40, audit_y, 7 * w + 6 * gap, 86, D.box(D.EVAL, fontsize=12))
    bar_w = 7 * w + 6 * gap
    for index, ident in enumerate(ids):
        entry_x = round((index * (w + gap) + w / 2) / bar_w, 3)
        page.edge(ident, "audit_bar", "", D.edge(
            D.C_AUDIT, dashed=True, width=1.2,
            extra="exitX=0.5;exitY=1;exitDx=0;exitDy=0;"
                  f"entryX={entry_x};entryY=0;entryDx=0;entryDy=0;endArrow=open;endFill=0;"))

    # ---------------------------------------------------------- the pieces
    top = audit_y + 150
    page.text("The pieces", 40, top - 34, 400, 24, D.subtitle(15))

    people = page.node("people", "Customer users &mdash; two roles", 40, top, 420, 340,
                       D.group("#ffffff", "#6c8ebf", 13))
    page.node("a_admin", "Admin", 90, 56, 34, 62, D.actor(13), parent=people)
    page.node("a_appr", "Approver", 260, 56, 34, 62, D.actor(13), parent=people)
    page.node("roles_note",
              "<div style='font-size:11px;line-height:138%'><b>Admin</b> &mdash; connects the tenant and consents, "
              "loads the control scope, <b>runs the assessment</b>, reads results, asks for advisory or agentic "
              "remediation, downloads reports.<br/><br/><b>Approver</b> &mdash; reviews what an agentic fix will change "
              "and signs or rejects it. Nothing agentic reaches the tenant without that signature, and an Admin cannot "
              "approve their own request.</div>",
              20, 150, 380, 170, D.note(11), parent=people)

    mkt = page.node("marketplace", "AG ONE Marketplace &nbsp;&mdash;&nbsp; existing platform", 500, top, 620, 340,
                    D.group("#ffffff", "#9673a6", 13))
    page.node("m_catalog", D.card("Product catalogue", [
        "AG ONE SAFE listed with its three tiers",
    ], line_size=11, title_size=13), 24, 52, 572, 62, D.box(D.EVAL, fontsize=12), parent=mkt)
    page.node("m_sub", D.card("Subscription", [
        "Purchase creates the <b>tenant</b> and records the",
        "<b>tier entitlement</b> and the subscription state",
    ], line_size=11, title_size=13), 24, 130, 572, 76, D.box(D.EVAL, fontsize=12), parent=mkt)
    page.node("m_launch", D.card("Product launcher", [
        "\"AG ONE SAFE\" appears in the customer's",
        "dashboard; launching hands off to the SAFE",
        "app service with tenant, tier and role",
    ], line_size=11, title_size=13), 24, 222, 572, 90, D.box(D.EVAL, fontsize=12), parent=mkt)

    plat = page.node("platform",
                     "AG ONE SAFE &nbsp;&mdash;&nbsp; separate app service deployment (ASP.NET Core 8), multi-tenant",
                     1160, top, 1420, 690, D.group("#ffffff", "#82b366", 14))

    def inner(ident, title, lines, lx, ly, lw, lh, palette):
        return page.node(ident, D.card(title, lines, line_size=11, title_size=13),
                         lx, ly, lw, lh, D.box(palette, fontsize=12), parent=plat)

    # column 0 ends with the connectors, so the arrow into the customer tenant
    # below is a straight vertical line
    inner("p_web", "Web UI + API", [
        "Where the tenant is connected, the scope is",
        "confirmed, the assessment is run, results are",
        "read, remediation is requested and signed, and",
        "reports are downloaded. Role-gated: Admin or",
        "Approver.",
    ], 24, 52, 430, 150, D.UI)

    inner("p_engine", "Assessment engine", [
        "Runs each control's own check by its type and",
        "applies that control's own pass/fail rules.",
        "Records the verdict, the reason and the",
        "evidence. <b>Knows nothing about any specific",
        "control</b> &mdash; which is why 117 becomes 600",
        "without touching it.",
    ], 24, 232, 430, 170, D.APP)

    inner("p_conn", "Connectors &mdash; by control type", [
        "<b>PowerShell</b> Exchange Online, Teams,",
        "SharePoint (out of process, hard timeout)",
        "<b>Graph API</b> Entra ID, policies, devices",
        "<b>MCP</b> tool calls to MCP-exposed services",
        "Azure Resource Manager and partner APIs use the",
        "same contract; a new provider is one class.",
    ], 24, 432, 430, 190, D.EXEC)

    inner("p_library", "Control library (data, not code)", [
        "117 CIS-aligned controls, mapped to NIST, held",
        "once and reused for every customer.",
        "Each row carries its <b>category</b>, its <b>execution",
        "type</b> (PowerShell / Graph API / MCP), the check",
        "to run, the rules that decide pass or fail, and",
        "the remediation and rollback payloads.",
    ], 484, 52, 430, 170, D.INFRA)

    inner("p_remed", "Remediation orchestrator", [
        "<b>Advisory</b> &mdash; asks the AI for guidance and",
        "steps; writes nothing to the tenant.",
        "<b>Agentic</b> &mdash; takes the AI's plan, enforces the",
        "approval gates, captures the rollback point,",
        "applies the change, re-assesses the control,",
        "and rolls back on request.",
    ], 484, 252, 430, 190, D.GATE)

    inner("p_reports", "Reporting", [
        "Posture by tier, category and framework;",
        "pass/fail per control with its reason; what was",
        "advised, changed, verified or rolled back.",
        "Downloadable evidence pack for an auditor.",
    ], 484, 472, 430, 150, D.PASS)

    inner("p_tenancy", "Tenancy + entitlement", [
        "One deployment, every customer. Each request is",
        "scoped to its tenant, and the tier decides which",
        "controls and which capabilities are in scope:",
        "assess (T1), advise (T2), act (T3).",
    ], 944, 52, 430, 150, D.WORKER)

    inner("p_workers", "Background workers", [
        "Assessments run off the request thread;",
        "scheduled re-assessment per tenant; approved",
        "agentic fixes wait for the maintenance window",
        "and run one task at a time.",
    ], 944, 232, 430, 150, D.WORKER)

    inner("p_sim", "Simulated tenant", [
        "The same checks and fixes run against a state",
        "file whose state really changes &mdash; demonstrable",
        "and testable with no customer tenant.",
    ], 944, 412, 430, 120, D.WARN)

    inner("p_audit", "Audit + evidence", [
        "Append-only, hash-chained, verifiable, and",
        "mirrored into the customer's own log.",
        "It is what the report is built from.",
    ], 944, 562, 430, 110, D.EVAL)

    ai = page.node("ai", "In-house AI &nbsp;&mdash;&nbsp; internal service", 2620, top, 380, 690,
                   D.group("#ffffff", "#d79b00", 13))
    page.node("ai_adv", D.card("Advisory generation", [
        "Turns a failed control, its evidence and its",
        "benchmark wording into guidance an engineer",
        "can act on: what is wrong, why it matters, and",
        "the exact steps or script to fix it.",
    ], line_size=11, title_size=13), 20, 52, 340, 130, D.box(D.WARN, fontsize=12), parent=ai)
    page.node("ai_plan", D.card("Agentic planning", [
        "Proposes the change, works out what it will",
        "touch and how reversible it is, and hands the",
        "plan to the Approver.",
    ], line_size=11, title_size=13), 20, 200, 340, 110, D.box(D.WARN, fontsize=12), parent=ai)
    page.node("ai_bound", D.card("Boundary", [
        "The AI <b>never</b> executes anything and never holds",
        "a tenant credential. Execution goes through the",
        "platform's own connectors, behind the same",
        "approval gates, with the same rollback point and",
        "the same audit trail.",
        "Every prompt and response is recorded with the",
        "task, so an advisory can be reviewed later.",
    ], line_size=11, title_size=13), 20, 330, 340, 200, D.box(D.GATE, fontsize=12), parent=ai)

    stores_y = top + 730
    tenant = page.node("tenant", "Customer tenant", 1160, stores_y, 620, 360,
                       D.group("#ffffff", "#56517e", 13))
    page.node("t_entra", D.card("Entra ID", [
        "The connector target. Admin consent grants the",
        "permission set the tier's controls need.",
    ], line_size=11, title_size=13), 24, 52, 572, 76, D.box(D.EXT, fontsize=12), parent=tenant)
    page.node("t_m365", D.card("Microsoft 365 workloads", [
        "Exchange Online, Teams, SharePoint, Defender &mdash;",
        "read for assessment, written only by an approved",
        "agentic fix",
    ], line_size=11, title_size=13), 24, 144, 572, 90, D.box(D.EXT, fontsize=12), parent=tenant)
    page.node("t_azure", D.card("Azure + MCP-exposed services", [
        "Azure subscriptions through a delegated role;",
        "MCP tool endpoints for anything that exposes one",
    ], line_size=11, title_size=13), 24, 250, 572, 84, D.box(D.EXT, fontsize=12), parent=tenant)

    page.node("sql", D.card("SAFE database &mdash; one database, all tiers", [
        "Control library: categories, execution types, CIS and NIST mappings",
        "Tenants and tier entitlements &bull; assessments, results and gaps",
        "Advisories &bull; agentic tasks, approvals and rollback points",
        "Audit chain &bull; report requests",
        "<hr size='1'/>Every row is scoped to a tenant; the tier decides what is in scope.",
    ], line_size=11, title_size=13), 1820, stores_y, 700, 0, D.store(D.DATA, 12))
    page.node("kv", D.card("Key Vault", [
        "One credential per customer",
        "tenant. The database holds a",
        "reference, never the secret.",
    ], line_size=11, title_size=13), 2560, stores_y, 440, 0, D.store(D.DATA, 12))

    # -------------------------------------------------------------- edges
    def wire(colour, dashed=False, width=2.2, size=12, extra=""):
        return D.edge(colour, dashed=dashed, width=width, fontsize=size, extra=extra)

    def ports(ex, ey, nx, ny):
        return (f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")

    page.edge("people", "marketplace", "buy a tier",
              wire(D.C_UI, extra=ports(1, 0.25, 0, 0.25)))
    page.edge("m_launch", "p_web", "hand-off: tenant + tier + role",
              wire("#9673a6", extra=ports(1, 0.5, 0, 0.8)))
    page.edge("people", "p_web", "assess, remediate, approve, download",
              wire(D.C_UI, extra=ports(0.85, 0, 0.35, 0)),
              waypoints=[(397, top - 16), (1334, top - 16)])

    for src_id, tgt_id, colour, extra in (
            ("p_web", "p_engine", D.C_SCAN, ports(0.5, 1, 0.5, 0)),
            ("p_engine", "p_conn", D.C_SCAN, ports(0.5, 1, 0.5, 0)),
            ("p_engine", "p_library", D.C_SCAN, ports(1, 0.3, 0, 0.7)),
            ("p_web", "p_remed", D.C_REMED, ports(1, 0.6, 0, 0.15)),
            ("p_remed", "p_conn", D.C_REMED, ports(0, 0.5, 1, 0.25)),
            ("p_audit", "p_reports", D.C_AUDIT, ports(0, 0.5, 1, 0.6)),
    ):
        page.edge(src_id, tgt_id, "", wire(colour, extra=extra))

    page.edge("p_remed", "ai_adv", "advisory and plan requests",
              wire("#d79b00", dashed=True, extra=ports(0.9, 0, 0.5, 0)),
              waypoints=[(2031, top + 20), (2810, top + 20)])
    page.edge("p_conn", "tenant", "reads for assessment; writes only what an Approver signed",
              wire(D.C_EXT, width=2.6, extra=ports(0.5, 1, 0.5, 0)))
    page.edge("p_conn", "p_sim", "or the simulated tenant",
              wire(D.C_EXT, dashed=True, extra=ports(1, 0.9, 0, 0.9)),
              waypoints=[(1629, top + 600)])
    page.edge("p_audit", "sql", "",
              wire(D.C_SECRET, dashed=True, extra=ports(0.6, 1, 0.3, 0)))
    page.edge("p_conn", "kv", "credential per run",
              wire(D.C_SECRET, dashed=True, extra=ports(0.95, 1, 0.5, 0)),
              waypoints=[(1592, top + 706), (2780, top + 706)])

    page.height = max(page.bottom_of("sql"), page.bottom_of("kv"),
                      page.bottom_of("tenant")) + 70
    return page
