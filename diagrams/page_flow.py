"""Page 2 - one flow, tenant onboarding through to a verified fix and rollback.

A cross-functional flow: who does what, in order, across five lanes. The steps
are numbered once, end to end, so the same numbering can be quoted in a document
or a demo script.
"""

from __future__ import annotations

import drawio_lib as D

LANE_X, LANE_W = 40, 3120
PHASES = [
    ("1 &nbsp;Onboard the tenant", "#dae8fc"),
    ("2 &nbsp;Baseline scan", "#d5e8d4"),
    ("3 &nbsp;Plan + rehearse", "#ffe6cc"),
    ("4 &nbsp;Approve", "#ffcccc"),
    ("5 &nbsp;Apply the fix", "#f8cecc"),
    ("6 &nbsp;Verify", "#d5e8d4"),
    ("7 &nbsp;Roll back &mdash; only if needed", "#fff2cc"),
]
COL_W, COL_GAP = 400, 30
LANES = [
    ("eng", "Cloud security<br/>engineer", 190),
    ("ciso", "CISO /<br/>approver", 190),
    ("plat", "AG ONE Safe<br/>platform", 430),
    ("tenant", "Customer tenant<br/>M365 / Azure", 210),
    ("audit", "Audit chain", 130),
]
LANE_TOP, LANE_GAP = 260, 30


def col(index: int) -> int:
    return 150 + index * (COL_W + COL_GAP)


def build() -> D.Page:
    page = D.Page("Flow - onboarding to fix and rollback", width=3260, height=1660)

    page.text("From tenant onboarding to a verified fix &mdash; and back out again",
              40, 20, 1800, 36, D.title(26))
    page.text(
        "One pass through the loop, in order, with the actor for every step. Steps 1 to 20 run in sequence; "
        "steps 21 to 24 run only if someone asks for the change to be reversed. <b>The first write to the customer tenant "
        "is step 16</b> &mdash; everything before it either reads or rehearses.",
        40, 62, 2400, 44, D.subtitle(13))

    # phase headers
    for index, (label, colour) in enumerate(PHASES):
        page.node(f"ph{index}", f"<b>{label}</b>", col(index), 186, COL_W, 46,
                  f"rounded=1;arcSize=20;whiteSpace=wrap;html=1;fillColor={colour};"
                  "strokeColor=#9aa4ae;align=center;verticalAlign=middle;fontSize=15;",
                  grow=False)

    lanes, bounds = {}, {}
    y = LANE_TOP
    for key, label, h in LANES:
        ident = f"lane_{key}"
        page.lane(ident, label, LANE_X, y, LANE_W, h, D.lane("app" if key == "plat" else
                                                             "ui" if key == "eng" else
                                                             "worker" if key == "ciso" else
                                                             "ext" if key == "tenant" else "eval",
                                                             fontsize=14))
        lanes[key], bounds[key] = ident, (y, y + h)
        y += h + LANE_GAP

    def step(ident, lane, phase, title, lines, row=0, palette=None, h=0):
        palette = palette or {
            "eng": D.UI, "ciso": D.WORKER, "plat": D.APP,
            "tenant": D.EXT, "audit": D.EVAL,
        }[lane]
        local_x = col(phase) - LANE_X
        local_y = 34 + row * 200
        return page.node(ident, D.card(title, lines, line_size=11, title_size=13),
                         local_x, local_y, COL_W, h, D.box(palette, fontsize=12),
                         parent=lanes[lane])

    # ------------------------------------------------------------ 1 onboard
    step("s1", "eng", 0, "<b>1</b> &nbsp;Register the tenant", [
        "Display name, directory id, the reference to",
        "the credential in Key Vault, and the target",
        "maturity level (L1 or L2)",
    ])
    step("s2", "plat", 0, "<b>2</b> &nbsp;Work out the smallest permission set", [
        "The consent list is built from the permissions",
        "the <u>enabled</u> controls actually need, so turning a",
        "benchmark section off shrinks the ask",
        "An onboarding script is generated from it",
    ])
    step("s3", "tenant", 0, "<b>3</b> &nbsp;Consent granted once", [
        "A global admin consents to that permission set",
        "Azure subscriptions are delegated through",
        "Lighthouse with a purpose-built role",
    ])
    step("s4", "plat", 0, "<b>4</b> &nbsp;Prove the connection works", [
        "A reachability and consent probe per workload:",
        "Graph, Exchange Online, Teams, SharePoint, ARM",
        "Anything amber is shown as one connector",
        "problem, not sixty failed controls",
    ], row=1)
    step("a1", "audit", 0, "Tenant onboarded", [
        "actor, permissions requested, delegation state",
    ])

    # --------------------------------------------------------------- 2 scan
    step("s5", "eng", 1, "<b>5</b> &nbsp;Start the baseline scan", [
        "Choose the target level; the request returns",
        "straight away and the page polls for progress",
    ])
    step("s6", "plat", 1, "<b>6</b> &nbsp;Run every enabled control", [
        "Each control carries its own check and its own",
        "pass/fail rules, read out of the catalog",
        "Eight run at a time, each with a timeout",
        "Read-only: this phase changes nothing",
    ])
    step("s7", "tenant", 1, "<b>7</b> &nbsp;Current configuration returned", [
        "PowerShell for Exchange Online, Teams and",
        "SharePoint; Graph and Azure APIs for the rest",
    ])
    step("s8", "plat", 1, "<b>8</b> &nbsp;Verdict, reason, and the gap list", [
        "Pass, fail, or excluded with a stated reason",
        "Severity-weighted posture score, and a gap for",
        "each failure carrying the reason and the action",
        "A gap that already existed keeps its history",
    ], row=1)
    step("a2", "audit", 1, "Scan started / completed", [
        "score, counts by outcome, evidence per control",
    ])

    # --------------------------------------------------------------- 3 plan
    step("s9", "eng", 2, "<b>9</b> &nbsp;Pick a gap and ask for a plan", [
        "From the roadmap, ordered by risk and effort",
    ])
    step("s10", "plat", 2, "<b>10</b> &nbsp;The agent writes the fix", [
        "The exact script or API call, rendered in full",
        "What it will touch: how many objects, which",
        "ones, their current value and the new value",
        "How many approvals it needs, and whether it",
        "can be reversed",
    ])
    step("s11", "tenant", 2, "<b>11</b> &nbsp;Rehearsal only", [
        "The fix runs in preview mode where the product",
        "supports it; writes are refused outright",
        "<b>Still nothing has been changed</b>",
    ])
    step("s12", "plat", 2, "<b>12</b> &nbsp;Rehearsal result attached to the task", [
        "The approver sees the same script that will run,",
        "byte for byte &mdash; not a description of it",
    ], row=1)
    step("a3", "audit", 2, "Plan created / rehearsed", [
        "rendered script, blast radius, approvals required",
    ])

    # ------------------------------------------------------------ 4 approve
    step("s13", "ciso", 3, "<b>13</b> &nbsp;Review and sign", [
        "Severity, what it touches, the script, and",
        "whether it can be undone",
        "One signature normally; <b>two different people</b>",
        "for a critical or destructive change",
        "Rejecting sends it back to step 9",
    ])
    step("s14", "plat", 3, "<b>14</b> &nbsp;Gates re-checked at the moment of writing", [
        "Approval present and still valid &bull; licence owned",
        "&bull; first fix on this tenant always stops for a",
        "human &bull; inside the maintenance window",
        "A missing licence blocks the fix even though it",
        "was approved, and becomes a quote instead",
    ])
    step("a4", "audit", 3, "Approval requested / signed", [
        "each signer recorded separately",
    ])

    # -------------------------------------------------------------- 5 apply
    step("s15", "plat", 4, "<b>15</b> &nbsp;Capture the way back", [
        "The settings the fix is about to change are",
        "re-read now &mdash; never from a cached scan &mdash; and",
        "stored with a fingerprint (SHA-256)",
    ])
    step("s16", "tenant", 4, "<b>16</b> &nbsp;The change is applied", [
        "The approved script runs in an isolated process",
        "with a hard timeout, or the approved API call is",
        "made through the delegated permission",
    ])
    step("s17", "plat", 4, "<b>17</b> &nbsp;Outcome recorded against the task", [
        "Success, output, duration, who ran it",
        "A failure leaves the gap open and does not stop",
        "the other fixes in the same wave",
    ], row=1)
    step("a5", "audit", 4, "Snapshot captured / fix applied", [
        "fingerprint of the previous state, full transcript",
    ])

    # ------------------------------------------------------------- 6 verify
    step("s18", "plat", 5, "<b>18</b> &nbsp;Re-check the control", [
        "The same check, the same rules, run again",
        "against the tenant &mdash; the platform never marks",
        "its own work as done",
    ])
    step("s19", "tenant", 5, "<b>19</b> &nbsp;New state returned", [
        "The evidence for the auditor is this answer,",
        "not the agent's claim",
    ])
    step("s20", "plat", 5, "<b>20</b> &nbsp;Pass &rarr; the gap is closed as verified", [
        "Fail &rarr; the gap stays open and the task is",
        "marked failed, with the way back still held",
        "The next full scan re-checks it anyway",
    ], row=1)
    step("a6", "audit", 5, "Verification completed", [
        "before and after, and the deciding evidence",
    ])

    # ----------------------------------------------------------- 7 rollback
    step("s21", "ciso", 6, "<b>21</b> &nbsp;Ask for the change to be reversed", [
        "Available whether the fix passed or failed,",
        "for as long as the way back still matches",
    ])
    step("s22", "plat", 6, "<b>22</b> &nbsp;Check, then replay the captured settings", [
        "If something else has moved the setting since,",
        "the rollback is <b>refused</b> rather than making a",
        "second unplanned change",
        "Otherwise the captured values are put back",
        "through the same connector that made the change",
    ])
    step("s23", "tenant", 6, "<b>23</b> &nbsp;Original settings restored", [
        "Then re-verified the same way as step 18",
    ])
    step("s24", "plat", 6, "<b>24</b> &nbsp;The gap reopens", [
        "Back to the roadmap with its full history intact,",
        "ready to be planned again",
    ], row=1)
    step("a7", "audit", 6, "Rollback executed", [
        "who asked, what was restored, and the re-check",
    ])

    # ------------------------------------------------------------- sequence
    # A hop that has a box sitting between its two ends is routed down the 30 px
    # gap to the right of its column rather than over that box. Sequence hops use
    # the left half of the gap, audit spokes the right half.
    def gap_x(phase: int, offset: int = 0) -> int:
        return col(phase) + COL_W + 15 + offset

    # y values the bypass channels turn at: level with the box being passed
    bypass_y = bounds["plat"][0] + 300
    spoke_y = (bounds["tenant"][0] + bounds["tenant"][1]) // 2

    def port(ex, ey, nx, ny) -> str:
        return (f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")

    def hop(src, tgt, kind, phase=0, colour="#3a4149", dashed=False, label="",
            width=2.4):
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

    sequence = [
        ("s1", "s2", "down", 0), ("s2", "s3", "gap", 0), ("s3", "s4", "up", 0),
        ("s4", "s5", "next", 0),
        ("s5", "s6", "down", 1), ("s6", "s7", "gap", 1), ("s7", "s8", "up", 1),
        ("s8", "s9", "next", 1),
        ("s9", "s10", "down", 2), ("s10", "s11", "gap", 2), ("s11", "s12", "up", 2),
        ("s12", "s13", "next", 2),
        ("s13", "s14", "down", 3), ("s14", "s15", "next", 3),
        ("s15", "s16", "gap", 4), ("s16", "s17", "up", 4), ("s17", "s18", "next", 4),
        ("s18", "s19", "gap", 5), ("s19", "s20", "up", 5),
    ]
    for src, tgt, kind, phase in sequence:
        hop(src, tgt, kind, phase)

    rollback = [("s21", "s22", "down", 6), ("s22", "s23", "gap", 6),
                ("s23", "s24", "up", 6)]
    hop("s20", "s21", "next", 5, colour="#b85450", dashed=True, width=2.2)
    for src, tgt, kind, phase in rollback:
        hop(src, tgt, kind, phase, colour="#b85450", dashed=True, width=2.2)

    page.edge("s13", "s9", "rejected &rarr; re-plan",
              D.edge("#b85450", dashed=True, width=2.0, fontsize=11,
                     extra=port(0.5, 0, 0.5, 0)),
              waypoints=[(col(3) + 200, 246), (col(2) + 200, 246)])
    page.edge("s20", "s18", "failed &rarr; the gap stays open",
              D.edge("#b85450", dashed=True, width=2.0, fontsize=11,
                     extra=port(0.85, 0, 0.85, 1)))

    for source, entry in (("s4", "a1"), ("s8", "a2"), ("s12", "a3"),
                          ("s17", "a5"), ("s20", "a6"), ("s24", "a7")):
        phase = int(entry[1:]) - 1
        page.edge(source, entry, "",
                  D.edge(D.C_AUDIT, dashed=True, width=1.4,
                         extra=port(1, 0.65, 1, 0.5) + "endArrow=open;endFill=0;"),
                  waypoints=[(gap_x(phase, 7), spoke_y)])
    page.edge("s14", "a4", "", D.edge(D.C_AUDIT, dashed=True, width=1.4,
                                     extra=port(0.5, 1, 0.5, 0) +
                                     "endArrow=open;endFill=0;"))

    # ---------------------------------------------------------------- notes
    notes_y = bounds["audit"][1] + 40
    page.node("note_read", D.card("Where the line is drawn", [
        "Steps 1 to 12 only read from the tenant. The first write happens at step 16, after a named human has "
        "signed step 13 and after the way back has been captured at step 15.",
    ], line_size=12, title_size=14), 150, notes_y, 1480, 0, D.box(D.GATE, fontsize=12))

    page.node("note_batch", D.card("The same flow, many fixes", [
        "Steps 9 to 20 run per gap. A wave of approved fixes can be queued for the customer's maintenance "
        "window and executed one task at a time, so one failure never takes the wave with it.",
    ], line_size=12, title_size=14), 1660, notes_y, 1490, 0, D.box(D.WORKER, fontsize=12))

    page.height = notes_y + 140
    return page
