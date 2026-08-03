"""Page 5 - remediation: advisory and agentic, with every gate, low level."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("Remediation - advisory + agentic (low level)", width=3200, height=2400)

    page.text("Remediation &mdash; advisory first, agentic behind a signature",
              40, 18, 1900, 34, D.title(24))
    page.text(
        "Both modes start from the same failed control and the same in-house AI call. <b>Advisory</b> returns words and "
        "writes nothing, and is the default from Tier 2. <b>Agentic</b> is Tier 3 only: the AI proposes, the gates decide, "
        "an Approver signs, and only then does the platform write &mdash; with a hash-verified rollback point already held.",
        40, 56, 2200, 46, D.subtitle(12))

    flow = D.edge(D.C_REMED)
    flow_d = D.edge(D.C_REMED, dashed=True)
    ok = D.edge("#2d7d33")
    bad = D.edge("#b85450")
    adv = D.edge("#2d7d33", width=2.2)

    def phase(ident, label, x, y, w, h, stroke="#b85450"):
        return page.node(ident, label, x, y, w, h, D.group("#ffffff", stroke, 12))

    def port(ex, ey, nx, ny):
        return (f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")

    # ------------------------------------------------------------- 1 choose
    p1 = phase("p_mode", "1 &nbsp;CHOOSE THE MODE &mdash; RemediationService.RequestAsync(findingId, mode)",
               40, 130, 700, 640, "#6c8ebf")

    page.node("f_open", D.card("Finding { Status = Open }", [
        "raised by a failed ControlResult; carries the reason,",
        "the required action, the evidence and the control's",
        "category, execution type and framework mappings",
    ], mono_lines=True, line_size=9), 30, 44, 640, 76, D.box(D.FAILC), parent=p1)

    page.node("m_ctrl", D.card("RemediationController.Request(findingId, RemediationMode)", [
        "[Authorize(Roles = \"Admin\")]&nbsp;&nbsp;<i>// the Admin asks; only an</i>",
        "<i>Approver can later sign an agentic change</i>",
    ], mono_lines=True, line_size=9), 30, 138, 640, 70, D.box(D.UI), parent=p1)

    page.node("m_tier", "tenant.Tier allows the requested mode ?", 30, 226, 640, 62,
              D.decision(11), parent=p1)
    page.node("m_tier_no", D.card("refused &mdash; Gate 0 (entitlement)", [
        "Tier 1 &rarr; assessment and reporting only",
        "Tier 2 &rarr; advisory allowed, agentic refused",
        "Tier 3 &rarr; both allowed",
        "The refusal is an upgrade prompt, not an error",
    ], line_size=9), 30, 306, 640, 78, D.box(D.WARN), parent=p1)

    page.node("m_context", D.card("Build the AI request &mdash; the same context for both modes", [
        "control.Title, Description, Rationale, Severity, Category",
        "control.AuditProcedure / RemediationProcedure (verbatim)",
        "control.CisControl, control.NistMappings[]",
        "result.Reason, result.RequiredAction, result.EvidenceJson",
        "action.Payload for the control's own remediation, if it has one",
        "tenant workload versions and the licences the tenant owns",
        "<i>no secrets, no tokens and no personal data leave the platform</i>",
    ], mono_lines=True, line_size=9), 30, 404, 640, 120, D.box(D.APP), parent=p1)

    page.node("m_ai", D.card("IAiClient.CompleteAsync(prompt, schema, ct)", [
        "the in-house AI service; response validated against a",
        "schema before it is used, and rejected if it does not",
        "match &mdash; the AI cannot introduce a free-form command",
        "prompt and response are stored with the task for review",
    ], mono_lines=True, line_size=9), 30, 540, 640, 84, D.box(D.WARN), parent=p1)

    for a, b in (("f_open", "m_ctrl"), ("m_ctrl", "m_tier")):
        page.edge(a, b, "", flow)
    page.edge("m_tier", "m_tier_no", "no", bad)
    page.edge("m_tier", "m_context", "yes", ok, waypoints=[(755, 356)])
    page.edge("m_context", "m_ai", "", flow)

    # ----------------------------------------------------------- 2 advisory
    p2 = phase("p_adv", "2 &nbsp;ADVISORY &mdash; AdvisoryService (Tier 2+): nothing is written",
               40, 810, 700, 620, "#82b366")

    page.node("adv_build", D.card("AdvisoryService.CreateAsync(finding, aiResponse)", [
        "Advisory {",
        "&nbsp;&nbsp; Summary&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// what is wrong, in one sentence</i>",
        "&nbsp;&nbsp; Impact&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// why it matters for this tenant</i>",
        "&nbsp;&nbsp; Steps[]&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// ordered, portal path or cmdlet</i>",
        "&nbsp;&nbsp; Script?&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// rendered, copyable, never executed here</i>",
        "&nbsp;&nbsp; ExpectedResult&nbsp;&nbsp;<i>// what a passing re-assessment will show</i>",
        "&nbsp;&nbsp; References[]&nbsp;&nbsp;&nbsp;&nbsp;<i>// CIS section, NIST mapping, vendor doc</i>",
        "&nbsp;&nbsp; ModelVersion, PromptId, GeneratedAt }",
    ], mono_lines=True, line_size=9), 30, 44, 640, 140, D.box(D.PASS), parent=p2)

    page.node("adv_guard", D.card("Guard-rails on the generated advice", [
        "&#8226; the script is <u>rendered from the control's own payload</u> where",
        "&nbsp;&nbsp; one exists, so the AI cannot invent a command",
        "&#8226; any script it does produce is shown as text only, marked",
        "&nbsp;&nbsp; \"not executed by AG ONE SAFE\"",
        "&#8226; sanitised for display; never handed to an executor in this mode",
    ], line_size=9), 30, 200, 640, 92, D.note(10), parent=p2)

    page.node("adv_state", D.card("What changes in the platform", [
        "Finding.Status stays <b>Open</b> &mdash; nothing has been fixed",
        "Finding.AdvisoryId points at the advice",
        "the Admin can mark it <b>Accepted</b> (we will do this),",
        "<b>Deferred</b> (with a reason and a date) or <b>Risk accepted</b>",
        "the next assessment is what closes it, if the customer",
        "acted on the advice",
    ], mono_lines=True, line_size=9), 30, 308, 640, 108, D.box(D.APP), parent=p2)

    page.node("adv_out", D.card("What the Admin gets", [
        "on screen, in the gap analysis, in the exported report, and",
        "in the evidence pack &mdash; with the model version and the prompt",
        "id recorded so any advisory can be reproduced or challenged",
    ], line_size=9), 30, 432, 640, 84, D.box(D.EVAL), parent=p2)

    page.node("adv_note", D.card("Why advisory ships first", [
        "It closes the loop for a customer on any tier above the first without ever writing to their tenant, and it is "
        "the same AI call and the same evidence the agentic path uses &mdash; so agentic becomes a deployment decision, "
        "not a rebuild.",
    ], line_size=10), 30, 532, 640, 72, D.note(10), parent=p2)

    page.edge("m_ai", "adv_build", "mode = Advisory", adv,
              waypoints=[(120, 790)])
    for a, b in (("adv_build", "adv_guard"), ("adv_guard", "adv_state"),
                 ("adv_state", "adv_out")):
        page.edge(a, b, "", adv)

    # ------------------------------------------------------------- 3 plan
    p3 = phase("p_plan", "3 &nbsp;AGENTIC PLAN &mdash; AiRemediationAgent : IRemediationAgent (Tier 3)",
               790, 130, 700, 640)

    page.node("pl_plan", D.card("PlanAsync(finding, aiResponse, ct) &rarr; RemediationPlan", [
        "1 BuildSteps(control.Actions) &mdash; Snapshot &rarr; Remediate &rarr; Rollback",
        "2 RenderScript(action.Payload, action.Parameters) &mdash; the AI chooses",
        "&nbsp;&nbsp; the parameter values; the <u>payload shape comes from the catalog</u>",
        "3 BlastRadiusAnalyzer.Analyze(evidence, parameters)",
        "4 DeriveImpactTier(severity, userImpact, destructive)",
        "5 RequiresApproval(plan, AgentPolicyOptions) &rarr; always true for agentic",
        "6 RequiredSignatures(plan) &rarr; 1 | 2",
        "7 EstimateDuration(parameters[\"estimatedSeconds\"])",
    ], mono_lines=True, line_size=9), 30, 44, 640, 132, D.box(D.APP), parent=p3)

    page.node("pl_valid", D.card("Plan validation before a human ever sees it", [
        "&#8226; the rendered command must match the catalog payload for this",
        "&nbsp;&nbsp; control, with only its declared {{tokens}} substituted",
        "&#8226; parameters pass the runtime allow-list (no ; | &amp; ` newline)",
        "&#8226; the control must publish a Rollback action, or the plan is",
        "&nbsp;&nbsp; marked <b>non-reversible</b> and says so at the top",
        "&#8226; a plan that fails validation is discarded, not shown",
    ], line_size=9), 30, 192, 640, 104, D.box(D.GATE), parent=p3)

    page.node("pl_task", D.card("RemediationTask { Mode = Agentic, Status = Planned }", [
        "FindingId, ControlDefinitionId, TenantId, Tier",
        "RenderedScript&nbsp;&nbsp;&nbsp;&nbsp;<i>// byte-for-byte what will run</i>",
        "ImpactTier&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// derived, not declared</i>",
        "BlastRadius&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// counters + impacted objects</i>",
        "Reversible, RequiresApproval, RequiredSignatures",
        "AiModelVersion, AiPromptId&nbsp;&nbsp;<i>// the plan is attributable</i>",
    ], mono_lines=True, line_size=9), 30, 312, 640, 108, D.box(D.APP), parent=p3)

    page.node("pl_dry", D.card("DryRunAsync(taskId) &mdash; rehearse, still no write", [
        "PowerShell &rarr; -WhatIf variant where the catalog publishes one,",
        "otherwise the rendered payload is returned as a preview",
        "Graph / MCP &rarr; read methods allowed; a write method or a",
        "state-changing tool call is <b>refused</b> while DryRun is true",
        "RemediationExecution { Kind = DryRun } attached to the task",
    ], mono_lines=True, line_size=9), 30, 436, 640, 100, D.box(D.EXEC), parent=p3)

    page.node("pl_note", D.card("What the Approver will see", [
        "The rendered command, the objects it will touch with their current and proposed values, the impact tier, "
        "whether it can be undone, and the advisory text the same AI call produced.",
    ], line_size=10), 30, 552, 640, 72, D.note(10), parent=p3)

    page.edge("m_ai", "pl_plan", "mode = Agentic", flow, waypoints=[(760, 300)])
    for a, b in (("pl_plan", "pl_valid"), ("pl_valid", "pl_task"), ("pl_task", "pl_dry")):
        page.edge(a, b, "", flow)

    # ------------------------------------------------------------- 4 sign
    p4 = phase("p_sign", "4 &nbsp;SIGN &mdash; ApprovalService: the human in the loop",
               790, 810, 700, 690)

    page.node("ap_req", D.card("RequestApprovalAsync(taskId) &rarr; ApprovalRequest", [
        "ApprovalRequest { Status = Pending, RequiredSignatures, ExpiresAt }",
        "task.Status = PendingApproval; the Approver is notified",
    ], mono_lines=True, line_size=9), 30, 44, 640, 72, D.box(D.APP), parent=p4)

    page.node("ap_decide", D.card("ApprovalsController.Decide(requestId, decision, comment)", [
        "[Authorize(Roles = \"Approver\")]&nbsp;&nbsp;<i>// the only role that can sign</i>",
        "the signer identity is the authenticated identity",
    ], mono_lines=True, line_size=9), 30, 132, 640, 72, D.box(D.UI), parent=p4)

    page.node("ap_self", "approverId == the Admin who requested it ?", 30, 220, 640, 62,
              D.decision(11), parent=p4)
    page.node("ap_self_no", D.card("rejected &mdash; separation of duties", [
        "the person who asked for the change cannot be the person",
        "who authorises it, even if they hold both roles",
    ], line_size=9), 30, 300, 640, 66, D.box(D.FAILC), parent=p4)

    page.node("ap_distinct", "approverId already in request.Signatures ?", 30, 382, 640, 62,
              D.decision(11), parent=p4)
    page.node("ap_sig", D.card("ApprovalSignature { ApproverId, Decision, Comment, SignedAt }", [
        "unique (ApprovalRequestId, ApproverId) &mdash; \"two distinct approvers\"",
        "is a database constraint, not a convention",
        "IsSatisfied(request) &rarr; Count(Approved) &ge; RequiredSignatures",
    ], mono_lines=True, line_size=9), 30, 462, 640, 82, D.box(D.APP), parent=p4)

    page.node("ap_state", D.card("ApprovalRequest.Status", [
        "<b>Approved</b> &rarr; task.Status = Approved, execution unlocked",
        "<b>Rejected</b> &rarr; task.Status = Planned; the Admin can ask for advisory",
        "&nbsp;&nbsp;&nbsp; instead, and the finding stays Open either way",
        "<b>Expired</b> &rarr; a stale approval can never authorise a later write",
    ], mono_lines=True, line_size=9), 30, 560, 640, 84, D.box(D.APP), parent=p4)

    page.edge("pl_dry", "ap_req", "", flow)
    page.edge("ap_req", "ap_decide", "", flow)
    page.edge("ap_decide", "ap_self", "", flow)
    page.edge("ap_self", "ap_self_no", "yes", bad)
    page.edge("ap_self", "ap_distinct", "no",
              D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)), waypoints=[(1475, 1061)])
    page.edge("ap_distinct", "ap_sig", "no", ok)
    page.edge("ap_sig", "ap_state", "", flow)

    # ------------------------------------------------------------ 5 write
    p5 = phase("p_exec", "5 &nbsp;WRITE &mdash; RemediationService.ExecuteAsync(taskId, ct)",
               1540, 130, 700, 1050)

    page.node("ex_gate", D.card("Gates re-checked at the moment of writing", [
        "tier still allows agentic &bull; approval present, satisfied and not",
        "expired &bull; requester &ne; approver &bull; licence owned &bull; first fix on",
        "this tenant already had its human gate &bull; inside the window",
    ], line_size=9), 30, 44, 640, 84, D.box(D.GATE), parent=p5)

    page.node("ex_lic", "control.RequiredLicence &sube; tenant.Skus ?", 30, 148, 640, 62,
              D.decision(11), parent=p5)
    page.node("ex_lic_no", D.card("refuse &mdash; Gate 5", [
        "ServiceEscalationService.RaiseAsync(finding, \"missing SKU\")",
        "an approved task still cannot execute; the gap becomes a",
        "commercial action, not a failed technical task",
    ], mono_lines=True, line_size=9), 30, 230, 640, 78, D.box(D.FAILC), parent=p5)

    page.node("ex_win", "inside the tenant's maintenance window ?", 30, 328, 640, 62,
              D.decision(11), parent=p5)
    page.node("ex_queue", D.card("stay queued in the RemediationBatch", [
        "MaintenanceWindowWorker picks it up when the window opens",
    ], line_size=9), 30, 410, 640, 52, D.box(D.WARN), parent=p5)

    page.node("ex_snap", D.card("SnapshotService.CaptureAsync(task, ct)", [
        "1 run the control's Snapshot action, or its Audit action, <u>now</u> &mdash;",
        "&nbsp;&nbsp; never from the cached assessment",
        "2 ConfigurationSnapshot { Payload = flat JSON of those settings }",
        "3 Sha256 = SHA256(canonical(Payload))",
        "4 persisted before a single write leaves the process",
    ], mono_lines=True, line_size=9), 30, 484, 640, 100, D.box(D.APP), parent=p5)

    page.node("ex_write", D.card("executor.ExecuteAsync(remediate payload, DryRun = false)", [
        "the same rendered text the Approver signed, through the same",
        "connector the control's type names:",
        "&nbsp;&nbsp; PowerShell &rarr; child process, secret in the environment,",
        "&nbsp;&nbsp;&nbsp;&nbsp; hard timeout, scratch script deleted",
        "&nbsp;&nbsp; Graph API &rarr; the write method the descriptor names",
        "&nbsp;&nbsp; MCP &rarr; the named tool call, with its declared arguments",
    ], mono_lines=True, line_size=9), 30, 608, 640, 116, D.box(D.EXEC), parent=p5)

    page.node("ex_rec", D.card("RemediationExecution { Kind = Execute }", [
        "Success, Output, Transcript, DurationMs, ExecutedBy, ExecutedAt",
        "task.Status = Executed",
    ], mono_lines=True, line_size=9), 30, 748, 640, 66, D.box(D.APP), parent=p5)

    page.node("ex_fail", D.card("execution failed", [
        "task.Status = Failed &bull; finding stays Open &bull; the wave continues:",
        "per-task isolation means one failure never aborts the rest",
        "the snapshot is retained, so a rollback is still possible",
    ], line_size=9), 30, 838, 640, 74, D.box(D.FAILC), parent=p5)

    page.node("ex_note", D.card("Why the snapshot comes first", [
        "Snapshots are the rollback contract. Before any write, the settings the fix is about to change are re-read and "
        "stored with a SHA-256 hash. Rollback replays them with the captured values, and refuses to run if the hash no "
        "longer matches.",
    ], line_size=10), 30, 932, 640, 88, D.note(10), parent=p5)

    right_b, left_b = 2225, 1555
    page.edge("ap_state", "ex_gate", "task.Status = Approved",
              D.edge(D.C_REMED, extra=port(1, 0.5, 0, 0.5)),
              waypoints=[(1515, 1420), (1515, 216)])
    page.edge("ex_gate", "ex_lic", "", flow)
    page.edge("ex_lic", "ex_lic_no", "no", bad)
    page.edge("ex_lic", "ex_win", "yes", D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)),
              waypoints=[(right_b, 309)])
    page.edge("ex_win", "ex_queue", "no", D.edge(D.C_CATALOG))
    page.edge("ex_win", "ex_snap", "yes / none required",
              D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)), waypoints=[(right_b, 489)])
    page.edge("ex_snap", "ex_write", "", flow)
    page.edge("ex_write", "ex_rec", "success", ok)
    page.edge("ex_write", "ex_fail", "failure",
              D.edge("#b85450", extra=port(0, 0.5, 0, 0.5)), waypoints=[(left_b, 796)])

    # ----------------------------------------------------------- 6 verify
    p6 = phase("p_verify", "6 &nbsp;VERIFY &mdash; the tenant decides, not the platform",
               1540, 1220, 700, 310, "#82b366")

    page.node("v_scan", D.card("AssessmentService.RunForControlAsync(tenantId, controlId)", [
        "AssessmentKind.Verification &mdash; a targeted re-assessment of this",
        "control only, through the same check, the same connector and",
        "the same pass/fail rules",
    ], mono_lines=True, line_size=9), 30, 44, 640, 80, D.box(D.APP), parent=p6)

    page.node("v_pass", "verification ControlResult.Outcome ?", 30, 146, 640, 62,
              D.decision(11, D.PASS), parent=p6)
    page.node("v_ok", D.card("Pass &rarr; Finding.Status = Verified", [
        "task.Status = Verified; the posture moves on the",
        "next assessment for a defensible reason",
    ], line_size=9), 30, 232, 310, 62, D.box(D.PASS), parent=p6)
    page.node("v_bad", D.card("Fail &rarr; finding stays Open", [
        "the fix did not take; rollback is available and",
        "the task shows as Failed",
    ], line_size=9), 360, 232, 310, 62, D.box(D.FAILC), parent=p6)

    page.edge("ex_rec", "v_scan", "",
              D.edge(D.C_REMED, extra=port(1, 0.5, 1, 0.5)),
              waypoints=[(right_b, 911), (right_b, 1304)])
    page.edge("v_scan", "v_pass", "", flow)
    page.edge("v_pass", "v_ok", "Pass", ok)
    page.edge("v_pass", "v_bad", "Fail", bad)

    # --------------------------------------------------------- 7 rollback
    p7 = phase("p_rb", "7 &nbsp;ROLL BACK &mdash; RemediationService.RollbackAsync(taskId, ct)",
               1540, 1570, 700, 620)

    page.node("rb_start", D.card("Approver or Admin requests a rollback", [
        "[Authorize(Roles = \"Approver,Admin\")] &bull; always an audit entry",
    ], mono_lines=True, line_size=9), 30, 44, 640, 56, D.box(D.UI), parent=p7)
    page.node("rb_has", "control publishes a Rollback action ?", 30, 122, 640, 62,
              D.decision(11), parent=p7)
    page.node("rb_none", D.card("non-reversible &mdash; and the Approver was told up front", [
        "controls whose state is a list rather than a set of scalars publish no rollback action; the plan says so "
        "before signing, rather than failing here",
    ], line_size=9), 30, 206, 640, 74, D.box(D.WARN), parent=p7)
    page.node("rb_hash", "SnapshotService.VerifyAsync &mdash; SHA-256 still matches live state ?",
              30, 302, 640, 70, D.decision(10), parent=p7)
    page.node("rb_drift", D.card("refuse &mdash; Gate 7 (snapshot integrity)", [
        "something else changed the setting since the snapshot was",
        "taken. Restoring a stale value would be a second unplanned",
        "change, so the rollback stops and asks for a fresh plan.",
    ], line_size=9), 30, 394, 640, 76, D.box(D.FAILC), parent=p7)
    page.node("rb_run", D.card("executor.ExecuteAsync(rollback payload)", [
        "ResolveTokens(rollback.Payload, snapshot):",
        "&nbsp;&nbsp; Set-OrganizationConfig -AuditDisabled {{AuditDisabled}}",
        "&nbsp;&nbsp; &rarr; the captured value, through the same connector that",
        "&nbsp;&nbsp;&nbsp;&nbsp; made the change, then re-verified as in phase 6",
    ], mono_lines=True, line_size=9), 30, 486, 640, 90, D.box(D.EXEC), parent=p7)

    page.edge("v_bad", "rb_start", "", flow_d)
    page.edge("rb_start", "rb_has", "", flow)
    page.edge("rb_has", "rb_none", "no", bad)
    page.edge("rb_has", "rb_hash", "yes", D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)),
              waypoints=[(right_b, 1723)])
    page.edge("rb_hash", "rb_drift", "no", bad)
    page.edge("rb_hash", "rb_run", "yes", D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)),
              waypoints=[(right_b, 1907)])
    page.edge("rb_run", "v_scan", "re-verify",
              D.edge(D.C_REMED, dashed=True, extra=port(0, 0.5, 0, 0.5)),
              waypoints=[(1500, 2110), (1500, 1304)])

    # -------------------------------------------------------- gate ladder
    col = D.Stack(130, gap=24)

    page.flow_node("ladder", D.card(
        "The gate chain &mdash; what has to be true before a write happens",
        [
            "<b>0 &nbsp;Entitlement</b> &nbsp;the tenant's tier must allow the mode. Agentic is Tier 3 only, and the "
            "check is made again at execution, not just at request time.",
            "<b>1 &nbsp;First remediation</b> &nbsp;the first agentic fix on any tenant always stops at the human gate, "
            "whatever its severity. &nbsp;<i>AgentPolicyOptions.RequireApprovalOnFirstRemediation</i>",
            "<b>2 &nbsp;Severity threshold</b> &nbsp;medium and above requires a signature. &nbsp;<i>ApprovalThreshold</i>",
            "<b>3 &nbsp;Multi-signature</b> &nbsp;critical impact or a destructive action requires two <u>distinct</u> "
            "approvers. &nbsp;<i>MultiSignatureThreshold</i>",
            "<b>4 &nbsp;Separation of duties</b> &nbsp;the Admin who requested the change cannot approve it, and "
            "(ApprovalRequestId, ApproverId) is unique in the database.",
            "<b>5 &nbsp;Large blast radius</b> &nbsp;above 250 impacted objects a second approver is added "
            "automatically. &nbsp;<i>LargeBlastRadiusThreshold</i>",
            "<b>6 &nbsp;Licence gate</b> &nbsp;a control needing an SKU the tenant lacks can never execute, approved or "
            "not &mdash; it becomes a quote instead.",
            "<b>7 &nbsp;Rehearsal</b> &nbsp;a write method or a state-changing tool call is refused while DryRun is "
            "true; where no -WhatIf variant exists the payload is rendered, never guessed.",
            "<b>8 &nbsp;Snapshot integrity</b> &nbsp;rollback refuses to restore a state whose hash no longer matches.",
            "<b>9 &nbsp;Timeout and isolation</b> &nbsp;every payload runs in a child process with a hard kill; one "
            "failed task never aborts the wave.",
            "<b>10 Maintenance window</b> &nbsp;batch waves execute only inside the tenant's window.",
            "<b>11 AI containment</b> &nbsp;the AI never executes anything, never holds a credential, and cannot widen "
            "a payload beyond the catalog's shape for that control.",
            "<hr size='1'/><i>Gates 0&ndash;5 decide whether and by whom it may be signed. Gates 6&ndash;11 decide "
            "whether the write is allowed to happen at all, and cannot be signed away.</i>",
        ], line_size=11), 2290, col, 870, D.box(D.GATE, fontsize=11))

    page.flow_node("modes", D.card("Advisory and agentic, side by side", [
        "<b>Same</b> &nbsp;the failed control, the evidence, the AI call, the framework mapping, the audit trail and the "
        "report line.",
        "<b>Advisory</b> &nbsp;output is words and an optional copyable script. Finding stays Open. No approval, no "
        "snapshot, no write. Available from Tier 2.",
        "<b>Agentic</b> &nbsp;output is a validated plan. Approval required, snapshot taken, write executed through the "
        "control's own connector, verification re-assessment, rollback available. Tier 3.",
        "<b>Either can follow the other</b> &nbsp;an advisory the customer never acted on can be escalated to agentic; "
        "a rejected agentic plan can fall back to advisory.",
    ], line_size=11), 2290, col, 870, D.box(D.APP, fontsize=11))

    page.flow_node("sig_matrix", D.card("How many signatures &mdash; worked examples", [
        "<b>Low</b>, no user impact, 3 objects, tenant has remediated before &rarr; <b>1 signature</b>",
        "<b>Medium</b>, no user impact, 12 objects &rarr; <b>1 signature</b>",
        "<b>Critical</b> or destructive, any size &rarr; <b>2 distinct approvers</b>",
        "<b>High</b>, 900 impacted mailboxes &rarr; <b>2 approvers</b> &mdash; the blast-radius gate added the second",
        "Any severity, the <u>first</u> agentic fix on the tenant &rarr; human gate regardless",
    ], line_size=11), 2290, col, 870, D.box(D.NEUTRAL, fontsize=11))

    page.flow_node("audit_trail", D.card("What the audit chain records for one fix", [
        "AdvisoryRequested &rarr; AdvisoryIssued (with model version and prompt id)",
        "&rarr; PlanCreated &rarr; DryRunCompleted &rarr; ApprovalRequested &rarr; ApprovalSigned (per signer)",
        "&rarr; SnapshotCaptured (with the hash) &rarr; RemediationExecuted &rarr; VerificationCompleted",
        "&rarr; RollbackExecuted, when it happens",
        "<hr size='1'/>Each entry carries the actor, the correlation id, the rendered payload and the SHA-256 of the "
        "previous entry. It is also what the customer's report is built from.",
    ], line_size=11), 2290, col, 870, D.box(D.EVAL, fontsize=11))

    page.flow_node("accept", D.card("Definition of done for a remediable control", [
        "1 advisory generated and reviewed &nbsp; 2 plan validated &nbsp; 3 rehearsed &nbsp; 4 signed &nbsp; "
        "5 executed &nbsp; 6 verification re-assessment flips it to <b>Verified</b> &nbsp; 7 rolled back &nbsp; "
        "8 confirmed back to <b>Open</b>.",
        "In simulation this whole sequence runs with no customer tenant, which is what makes it a CI test rather than "
        "a demo script.",
    ], line_size=11), 2290, col, 870, D.box(D.WARN, fontsize=11))

    page.height = max(page.bottom_of("p_rb"), page.bottom_of("accept")) + 60
    return page
