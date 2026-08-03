"""Page 2 - one flow: marketplace purchase through to a downloaded report.

A cross-functional flow with one lane per actor. Steps are numbered once, end to
end, so the same numbering can be quoted in the document or a demo script.
Advisory and agentic remediation are shown as the two branches of step 16.
"""

from __future__ import annotations

import drawio_lib as D

LANE_X, LANE_W = 40, 3540
PHASES = [
    ("1 &nbsp;Subscribe<br/>AG ONE Marketplace", "#e1d5e7"),
    ("2 &nbsp;Launch<br/>hand-off to SAFE", "#dae8fc"),
    ("3 &nbsp;Connect + consent<br/>connector approval flow", "#dae8fc"),
    ("4 &nbsp;Control scope<br/>library by tier", "#fff2cc"),
    ("5 &nbsp;Assess<br/>by control type", "#d5e8d4"),
    ("6 &nbsp;Results<br/>pass / fail + why", "#e1d5e7"),
    ("7 &nbsp;Remediate<br/>advisory or agentic", "#ffcccc"),
    ("8 &nbsp;Report<br/>generate + download", "#d5e8d4"),
]
COL_W, COL_GAP = 400, 30
LANES = [
    ("admin", "Customer<br/><b>Admin</b>", 200),
    ("approver", "Customer<br/><b>Approver</b>", 190),
    ("agone", "AG ONE<br/>Marketplace", 200),
    ("ai", "In-house AI", 200),
    ("safe", "AG ONE SAFE<br/>app service", 430),
    ("tenant", "Customer tenant<br/>Entra / M365 / Azure", 210),
    ("audit", "Audit chain<br/>&amp; reports", 140),
]
LANE_TOP, LANE_GAP = 290, 30


def col(index: int) -> int:
    return 170 + index * (COL_W + COL_GAP)


def build() -> D.Page:
    page = D.Page("Flow - marketplace to report", width=3700, height=2000)

    page.text("End-to-end flow &mdash; from the AG ONE Marketplace to a downloaded report",
              40, 20, 2000, 36, D.title(26))
    page.text(
        "Steps 1 to 16 and 22 to 23 are the same for every customer. Step 16 forks: <b>advisory</b> remediation changes "
        "nothing and is available from Tier 2; <b>agentic</b> remediation is available from Tier 3 and reaches the tenant "
        "only after an Approver signs it. <b>The only write to a customer tenant in this whole flow is step 19.</b>",
        40, 62, 2600, 46, D.subtitle(13))

    for index, (label, colour) in enumerate(PHASES):
        page.node(f"ph{index}", f"<b>{label}</b>", col(index), 196, COL_W, 62,
                  f"rounded=1;arcSize=16;whiteSpace=wrap;html=1;fillColor={colour};"
                  "strokeColor=#9aa4ae;align=center;verticalAlign=middle;fontSize=14;",
                  grow=False)

    lane_kind = {"admin": "ui", "approver": "worker", "agone": "eval", "safe": "app",
                 "ai": "worker", "tenant": "ext", "audit": "eval"}
    lanes, bounds = {}, {}
    y = LANE_TOP
    for key, label, h in LANES:
        ident = f"lane_{key}"
        page.lane(ident, label, LANE_X, y, LANE_W, h, D.lane(lane_kind[key], fontsize=13))
        lanes[key], bounds[key] = ident, (y, y + h)
        y += h + LANE_GAP

    palette = {"admin": D.UI, "approver": D.GATE, "agone": D.EVAL, "safe": D.APP,
               "ai": D.WARN, "tenant": D.EXT, "audit": D.EVAL}

    def step(ident, lane, phase, title, lines, row=0, fill=None, h=0):
        return page.node(ident, D.card(title, lines, line_size=11, title_size=13),
                         col(phase) - LANE_X, 34 + row * 200, COL_W, h,
                         D.box(fill or palette[lane], fontsize=12), parent=lanes[lane])

    # -------------------------------------------------------- 1 subscribe
    step("s1", "admin", 0, "<b>1</b> &nbsp;Choose AG ONE SAFE and a tier", [
        "The customer browses the AG ONE Marketplace,",
        "picks AG ONE SAFE and selects <b>Tier 1, 2 or 3</b>",
    ])
    step("s2", "agone", 0, "<b>2</b> &nbsp;Subscribe", [
        "The purchase creates the customer as a <b>new",
        "tenant</b>, records the <b>tier entitlement</b> and the",
        "subscription state, and lists &quot;AG ONE SAFE&quot; in",
        "their product dashboard",
    ])
    step("s3", "safe", 0, "<b>3</b> &nbsp;Tenant provisioned in SAFE", [
        "SAFE receives the tenant and its tier, creates",
        "the tenant record, and derives the control scope",
        "and the capabilities the tier allows",
        "Global settings stay shared; tenant settings are",
        "created empty, ready for onboarding",
    ], row=1)
    step("a1", "audit", 0, "Tenant provisioned", [
        "subscription reference, tier, who purchased it",
    ])

    # ----------------------------------------------------------- 2 launch
    step("s4", "admin", 1, "<b>4</b> &nbsp;Launch the product", [
        "From the AG ONE dashboard the Admin opens",
        "AG ONE SAFE",
    ])
    step("s5", "agone", 1, "<b>5</b> &nbsp;Hand off to the SAFE deployment", [
        "AG ONE passes the signed-in identity, the tenant",
        "and the tier to the SAFE app service, which is a",
        "separate deployment",
        "The user arrives as <b>Admin</b> or <b>Approver</b> &mdash; there",
        "are no other roles",
    ])
    step("a2", "audit", 1, "Product launched", [
        "identity, tenant, tier, role",
    ])

    # ---------------------------------------------------------- 3 connect
    step("s6", "admin", 2, "<b>6</b> &nbsp;Start the Entra connector", [
        "The Admin starts onboarding and chooses the",
        "workloads in scope for the tier",
    ])
    step("s7", "safe", 2, "<b>7</b> &nbsp;Build the consent request", [
        "The permission set is assembled from the",
        "permissions the <b>controls in the tier's scope</b>",
        "actually need &mdash; nothing wider",
        "SAFE generates the consent URL / script and the",
        "delegated-role definition for Azure",
    ])
    step("s8", "tenant", 2, "<b>8</b> &nbsp;Admin consents", [
        "The customer's Global Administrator approves the",
        "permission set for the SAFE application",
        "Azure subscriptions are delegated for the Azure",
        "controls",
    ])
    step("s9", "safe", 2, "<b>9</b> &nbsp;Verify the connection", [
        "A reachability and consent probe per connector:",
        "Graph, Exchange Online, Teams, SharePoint, Azure,",
        "MCP endpoints",
        "Credential reference stored in Key Vault; anything",
        "amber shows as one connector problem, not 117",
        "failed controls",
    ], row=1)
    step("a3", "audit", 2, "Consent granted / connectors verified", [
        "permissions requested and granted, probe results",
    ])

    # ------------------------------------------------------------ 4 scope
    step("s10", "safe", 3, "<b>10</b> &nbsp;Load the predefined controls", [
        "The library is already in the SAFE database &mdash; no",
        "authoring needed at onboarding",
        "Selected by <b>tier</b>, presented by <b>category</b>, each",
        "control carrying its <b>execution type</b>:",
        "PowerShell &bull; Graph API &bull; MCP",
    ])
    step("s11", "admin", 3, "<b>11</b> &nbsp;Confirm the scope", [
        "The Admin reviews the categories in scope and can",
        "exclude a category or an individual control, which",
        "narrows the permission ask on the next consent",
    ])
    step("a4", "audit", 3, "Scope confirmed", [
        "controls in scope, exclusions and who made them",
    ])

    # ----------------------------------------------------------- 5 assess
    step("s12", "admin", 4, "<b>12</b> &nbsp;Run the assessment", [
        "The Admin starts it; the request returns straight",
        "away and the page polls for progress",
        "Can also run on a schedule",
    ])
    step("s13", "safe", 4, "<b>13</b> &nbsp;Execute every control in scope", [
        "One engine, three runtimes, chosen per control:",
        "&nbsp;&nbsp;<b>PowerShell</b> &rarr; script in an isolated process",
        "&nbsp;&nbsp;<b>Graph API</b> &rarr; request descriptor over HTTPS",
        "&nbsp;&nbsp;<b>MCP</b> &rarr; tool call to an MCP server",
        "Run in parallel with a per-control timeout.",
        "<b>Read-only: this phase changes nothing</b>",
    ])
    step("s14", "tenant", 4, "<b>14</b> &nbsp;Current configuration returned", [
        "Whatever the control asked for, as JSON &mdash; the",
        "evidence behind the verdict",
    ])
    step("a5", "audit", 4, "Assessment started / completed", [
        "duration, counts by outcome, evidence per control",
    ])

    # ---------------------------------------------------------- 6 results
    step("s15", "safe", 5, "<b>15</b> &nbsp;Verdict, reason and evidence", [
        "Each control's own rules decide <b>Pass</b> or <b>Fail</b>.",
        "A failure carries <b>why it failed</b> in plain English,",
        "the value that was found, and the action that",
        "would close it.",
        "Not-applicable and unreachable controls are",
        "reported separately, never as a pass.",
    ])
    step("s16", "admin", 5, "<b>16</b> &nbsp;Review the results", [
        "Posture by category and by framework, the failed",
        "controls ranked by risk, and the evidence behind",
        "each one",
        "The Admin decides what to do with each failure",
    ])
    step("a6", "audit", 5, "Results published", [
        "posture, gaps opened, gaps closed since last run",
    ])

    # -------------------------------------------------------- 7 remediate
    step("s17", "admin", 6, "<b>17</b> &nbsp;Choose how to fix it", [
        "<b>Advisory</b> &mdash; tell me how (Tier 2+)",
        "<b>Agentic</b> &mdash; do it for me (Tier 3)",
        "Either way the failure, its evidence and the",
        "control's own remediation guidance go to the AI",
    ])
    step("s18", "ai", 6, "<b>18</b> &nbsp;AI produces the remediation", [
        "<b>Advisory</b>: what is wrong, why it matters, the",
        "exact steps or script, and the expected result &mdash;",
        "delivered as guidance, <u>nothing is changed</u>",
        "<b>Agentic</b>: a plan &mdash; the change to make, what it",
        "will touch, how reversible it is, and how many",
        "approvals it needs",
    ])
    step("s19", "approver", 6, "<b>19</b> &nbsp;Approve the agentic change", [
        "The Approver sees the plan, the objects it will",
        "touch and the exact command that will run, then",
        "signs or rejects it",
        "Two different approvers for a critical or",
        "destructive change; an Admin cannot approve their",
        "own request; rejecting returns it to step 17",
    ])
    step("s20", "safe", 6, "<b>20</b> &nbsp;Apply it, then prove it", [
        "Gates re-checked at the moment of writing: signed,",
        "licensed, in the maintenance window, tier allows it",
        "The current settings are captured and fingerprinted",
        "as the rollback point <u>before</u> the change",
        "The change runs through the same connector the",
        "control uses, then the control is <b>re-assessed</b>",
    ], row=1)
    step("s21", "tenant", 6, "<b>21</b> &nbsp;The change is applied, then re-read", [
        "The one write in this flow. The tenant's own answer",
        "on the re-read is what marks the control fixed &mdash;",
        "not the platform's claim",
        "<b>Rollback</b>: the captured settings are replayed, and",
        "refused if something else has moved them since",
    ])
    step("a7", "audit", 6, "Advisory issued / approved / applied / rolled back", [
        "AI prompt and response, signer, script, before and after",
    ])

    # ----------------------------------------------------------- 8 report
    step("s22", "admin", 7, "<b>22</b> &nbsp;Ask for the report, then download it", [
        "For the whole tenant, a date range, or a single",
        "category. Re-assess on a schedule and the next",
        "report shows the movement.",
    ])
    step("s23", "safe", 7, "<b>23</b> &nbsp;Build it from the record and return it", [
        "Posture by tier, category and framework &bull; pass/fail",
        "per control with its reason and evidence &bull; what was",
        "advised, changed, verified or rolled back, and by whom",
        "&bull; the CIS and NIST mapping behind every line",
        "Returned as PDF or spreadsheet, with a",
        "machine-readable evidence pack alongside it",
    ])
    step("a8", "audit", 7, "Report generated / downloaded", [
        "who generated it, what range, what it covered",
    ])

    # --------------------------------------------------------- sequence
    def gap_x(phase: int, offset: int = 0) -> int:
        return col(phase) + COL_W + 15 + offset

    def port(ex, ey, nx, ny) -> str:
        return (f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")

    bypass_y = bounds["safe"][0] + 300
    spoke_y = (bounds["tenant"][0] + bounds["tenant"][1]) // 2

    def hop(src, tgt, kind, phase=0, colour="#3a4149", dashed=False, label="", width=2.4):
        style = D.edge(colour, dashed=dashed, width=width, fontsize=11)
        if kind == "down":
            page.edge(src, tgt, label, style + port(0.5, 1, 0.5, 0))
        elif kind == "up":
            page.edge(src, tgt, label, style + port(0.5, 0, 0.5, 1))
        elif kind == "next":
            page.edge(src, tgt, label, style + port(1, 0.5, 0, 0.5))
        elif kind == "gap":
            page.edge(src, tgt, label, style + port(1, 0.35, 1, 0.5),
                      waypoints=[(gap_x(phase, -8), bypass_y)])
        else:
            raise ValueError(kind)

    for src, tgt, kind, phase in [
        ("s1", "s2", "down", 0), ("s2", "s3", "down", 0), ("s3", "s4", "next", 0),
        ("s4", "s5", "down", 1), ("s5", "s6", "next", 1),
        ("s6", "s7", "down", 2), ("s7", "s8", "gap", 2), ("s8", "s9", "up", 2),
        ("s9", "s10", "next", 2),
        ("s10", "s11", "up", 3), ("s11", "s12", "next", 3),
        ("s12", "s13", "down", 4), ("s13", "s14", "down", 4), ("s14", "s15", "next", 4),
        ("s15", "s16", "up", 5), ("s16", "s17", "next", 5),
    ]:
        hop(src, tgt, kind, phase)

    # Step 17 forks. These hops all cross lanes that already have a box in the
    # same column, so each one gets its own vertical channel in the 30 px gap on
    # one side of the column: three on the left, three on the right.
    advisory = D.edge("#2d7d33", width=2.2, fontsize=11)
    agentic = D.edge("#b85450", width=2.4, fontsize=11)
    left = lambda offset: col(6) - 30 + offset
    right = lambda offset: col(6) + COL_W + offset

    page.edge("s17", "s18", "request", advisory + port(0, 0.5, 0, 0.5),
              waypoints=[(left(16), bounds["approver"][0] + 90),
                         (left(16), bounds["ai"][0] + 90)])
    page.edge("s18", "s16", "advisory", advisory
              + "dashed=1;dashPattern=6 4;" + port(0, 0.75, 1, 0.75),
              waypoints=[(left(4), bounds["ai"][0] + 130),
                         (left(4), bounds["admin"][0] + 130)])
    page.edge("s18", "s19", "plan", agentic + port(0.5, 0, 0.5, 1))
    page.edge("s19", "s20", "signed", agentic + port(1, 0.5, 1, 0.35),
              waypoints=[(right(10), bounds["approver"][0] + 95),
                         (right(10), bypass_y)])
    page.edge("s20", "s21", "", agentic + port(0.5, 1, 0.5, 0))
    page.edge("s21", "s20", "", D.edge("#b85450", dashed=True, width=2.0)
              + port(1, 0.5, 1, 0.75),
              waypoints=[(right(22), spoke_y)])
    page.edge("s21", "s22", "", agentic + port(1, 0.2, 0, 0.5),
              waypoints=[(right(34), spoke_y - 40)])

    hop("s22", "s23", "down", 7)

    for source, entry in (("s3", "a1"), ("s5", "a2"), ("s9", "a3"), ("s10", "a4"),
                          ("s13", "a5"), ("s15", "a6"), ("s20", "a7"), ("s23", "a8")):
        phase = int(entry[1:]) - 1
        page.edge(source, entry, "",
                  D.edge(D.C_AUDIT, dashed=True, width=1.4,
                         extra=port(1, 0.65, 1, 0.5) + "endArrow=open;endFill=0;"),
                  waypoints=[(gap_x(phase, 7), spoke_y)])

    # ------------------------------------------------------------- notes
    notes_y = bounds["audit"][1] + 40
    page.node("note_write", D.card("Where the line is drawn", [
        "Steps 1 to 18 never change a customer tenant: onboarding reads, assessment reads, and advisory remediation "
        "produces words. <b>Step 19 is a human signature and step 21 is the only write</b> &mdash; and the rollback point "
        "is captured in step 20, before it.",
    ], line_size=12, title_size=14), 170, notes_y, 1120, 0, D.box(D.GATE, fontsize=12))

    page.node("note_tier", D.card("What each tier unlocks", [
        "<b>Tier 1</b> steps 1&ndash;16 and 22&ndash;23: assess and report.",
        "<b>Tier 2</b> adds the advisory branch of steps 17&ndash;18, and scheduled re-assessment.",
        "<b>Tier 3</b> adds the agentic branch: steps 19&ndash;21, with approval, rollback and verification.",
    ], line_size=12, title_size=14), 1320, notes_y, 1120, 0, D.box(D.UI, fontsize=12))

    page.node("note_ai", D.card("What the AI does and does not do", [
        "It writes the advisory and plans the agentic change from the failed control, its evidence and the control's own "
        "guidance. It <b>never executes anything</b> and never holds a tenant credential &mdash; execution goes through the "
        "platform's connectors, behind the gates, with the prompt and response recorded against the task.",
    ], line_size=12, title_size=14), 2470, notes_y, 1110, 0, D.box(D.WARN, fontsize=12))

    page.height = max(page.bottom_of(i) for i in
                      ("note_write", "note_tier", "note_ai")) + 70
    return page
