"""Page 3 - remediation pipeline and every safety gate, low level."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("03 - Remediation + safety gates (low level)", width=3160, height=2320)

    page.text("Remediation flow &mdash; plan, rehearse, sign, write, verify, roll back",
              40, 18, 1700, 32, D.title(23))
    page.text(
        "The agent proposes; the gates decide. Nothing on this page writes to a customer tenant until every gate "
        "on the right-hand ladder has been satisfied, and nothing is written without a hash-verified rollback point.",
        40, 52, 2000, 40, D.subtitle(12))

    flow = D.edge(D.C_REMED)
    flow_d = D.edge(D.C_REMED, dashed=True)
    ok = D.edge("#2d7d33")
    bad = D.edge("#b85450")

    def phase(ident, label, x, y, w, h, stroke="#b85450"):
        return page.node(ident, label, x, y, w, h, D.group("#ffffff", stroke, 12))

    # ----------------------------------------------------------------- plan
    p1 = phase("p_plan", "1 &nbsp;PLAN &mdash; RemediationService.PlanAsync(findingId, ct)", 40, 150, 640, 600)

    page.node("f_open", D.card("Finding { Status = Open }", [
        "raised by a failed control result; carries Reason,",
        "RequiredAction, evidence and the control's metadata",
    ], mono_lines=True, line_size=9), 30, 44, 580, 66, D.box(D.FAILC), parent=p1)
    page.node("pl_ctrl", D.card("RemediationController.Plan(findingId)", [
        "[Authorize(Roles = \"Engineer,Ciso\")]",
    ], mono_lines=True, line_size=9), 30, 132, 580, 56, D.box(D.UI), parent=p1)
    page.node("pl_agent", D.card("PolicyDrivenRemediationAgent.PlanAsync(finding, ct)", [
        "1 BuildStepsAsync(control.Actions) &mdash; Snapshot &rarr; Remediate &rarr; Rollback",
        "2 RenderScript(action.Payload, action.Parameters) &mdash; {{token}} substitution",
        "3 BlastRadiusAnalyzer.Analyze(finding.EvidenceJson, action.Parameters)",
        "4 DeriveImpactTier(control.Severity, control.UserImpact, destructive)",
        "5 RequiresApproval(plan, AgentPolicyOptions) &rarr; bool",
        "6 RequiredSignatures(plan) &rarr; 1 | 2",
        "7 EstimateDuration(parameters[\"estimatedSeconds\"])",
    ], mono_lines=True, line_size=9), 30, 210, 580, 130, D.box(D.APP), parent=p1)
    page.node("pl_task", D.card("RemediationTask { Status = Planned }", [
        "FindingId, ControlDefinitionId, TenantId",
        "RenderedScript&nbsp;&nbsp;&nbsp;&nbsp;<i>// byte-for-byte what will run</i>",
        "ImpactTier&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// derived, not declared</i>",
        "BlastRadius&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// counters + impacted objects</i>",
        "Reversible&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// false when no rollback payload</i>",
        "RequiresApproval, RequiredSignatures, EstimatedSeconds",
    ], mono_lines=True, line_size=9), 30, 362, 580, 118, D.box(D.APP), parent=p1)
    page.node("pl_note", D.card("What the approver sees", [
        "The rendered script, the blast-radius table (object name, current value, proposed value), "
        "the impact tier and, when there is no rollback payload, an up-front "
        "<b>non-reversible</b> warning &mdash; which is honest, rather than failing at rollback time.",
    ], line_size=10), 30, 496, 580, 82, D.note(10), parent=p1)

    for a, b in (("f_open", "pl_ctrl"), ("pl_ctrl", "pl_agent"), ("pl_agent", "pl_task")):
        page.edge(a, b, "", flow)

    # -------------------------------------------------------------- dry run
    p2 = phase("p_dry", "2 &nbsp;REHEARSE &mdash; RemediationService.DryRunAsync(taskId, ct)", 40, 790, 640, 430)

    page.node("dr_call", D.card("executor.ExecuteAsync(request with DryRun = true)", [
        "ExecutionRequest { Payload = rendered remediation payload,",
        "&nbsp;&nbsp; DryRun = true, Mode = tenant.ExecutionMode }",
    ], mono_lines=True, line_size=9), 30, 44, 580, 70, D.box(D.EXEC), parent=p2)
    page.node("dr_ps", D.card("PowerShell", [
        "-WhatIf variant where the catalog publishes one",
        "otherwise the rendered payload is returned as a",
        "preview &mdash; never a guess at a safe subset of it",
    ], line_size=9), 30, 136, 280, 84, D.box(D.EXEC), parent=p2)
    page.node("dr_http", D.card("Graph / ARM / HTTP", [
        "GET and HEAD are reads and are allowed",
        "any other method is a write and is <b>refused</b>",
        "while DryRun is true",
    ], line_size=9), 330, 136, 280, 84, D.box(D.EXEC), parent=p2)
    page.node("dr_exec", D.card("RemediationExecution { Kind = DryRun }", [
        "Output, Transcript, DurationMs, Success, ExecutedBy",
        "attached to the task and to the audit chain",
    ], mono_lines=True, line_size=9), 30, 244, 580, 66, D.box(D.APP), parent=p2)
    page.node("dr_gate", D.card("Gate 6 &mdash; nothing was written", [
        "The rehearsal proves the payload parses, the session connects and the target objects "
        "exist. It is required before Execute when "
        "<b>AgentPolicyOptions.DryRunRequiredBeforeExecute</b> is set.",
    ], line_size=10), 30, 330, 580, 78, D.note(10), parent=p2)

    page.edge("dr_call", "dr_ps", "", flow)
    page.edge("dr_call", "dr_http", "", flow)
    page.edge("dr_ps", "dr_exec", "", flow)
    page.edge("dr_http", "dr_exec", "", flow)
    page.edge("pl_task", "dr_call", "engineer clicks Dry run", flow)

    # ------------------------------------------------------------- approval
    p3 = phase("p_appr", "3 &nbsp;SIGN &mdash; ApprovalService (human in the loop)", 40, 1260, 640, 620)

    page.node("ap_req", D.card("RemediationService.RequestApprovalAsync(taskId)", [
        "&rarr; ApprovalService.RequestAsync(task, task.RequiredSignatures)",
        "ApprovalRequest { Status = Pending, RequiredSignatures, ExpiresAt }",
        "task.Status = PendingApproval",
    ], mono_lines=True, line_size=9), 30, 44, 580, 80, D.box(D.APP), parent=p3)
    page.node("ap_decide", D.card("ApprovalsController.Decide(requestId, decision, comment)", [
        "[Authorize(Roles = \"Ciso\")] &mdash; the signer identity is the",
        "authenticated identity, recorded in the audit chain",
    ], mono_lines=True, line_size=9), 30, 146, 580, 74, D.box(D.UI), parent=p3)
    page.node("ap_distinct", "approverId already in request.Signatures ?", 30, 244, 580, 66,
              D.decision(11), parent=p3)
    page.node("ap_reject", D.card("rejected &mdash; the same person cannot sign twice", [
        "this is what makes \"two distinct approvers\" real",
    ], line_size=9), 30, 336, 580, 56, D.box(D.FAILC), parent=p3)
    page.node("ap_sig", D.card("ApprovalSignature { ApproverId, Decision, Comment, SignedAt }", [
        "IsSatisfied(request) &rarr; Signatures.Count(Approved) &ge; RequiredSignatures",
    ], mono_lines=True, line_size=9), 30, 412, 580, 62, D.box(D.APP), parent=p3)
    page.node("ap_state", D.card("ApprovalRequest.Status", [
        "<b>Approved</b> &rarr; task.Status = Approved, execution unlocked",
        "<b>Rejected</b> &rarr; task.Status = Planned, finding stays Open",
        "<b>Expired</b> &rarr; ExpireStaleAsync(ttl); a stale approval can never",
        "&nbsp;&nbsp;&nbsp; authorise a write later",
    ], mono_lines=True, line_size=9), 30, 496, 580, 90, D.box(D.APP), parent=p3)

    page.edge("dr_exec", "ap_req", "", flow)
    page.edge("ap_req", "ap_decide", "", flow)
    page.edge("ap_decide", "ap_distinct", "", flow)
    page.edge("ap_distinct", "ap_reject", "yes", bad)
    page.edge("ap_distinct", "ap_sig", "no",
              D.edge("#2d7d33", extra="exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
                                      "entryX=1;entryY=0.5;entryDx=0;entryDy=0;"),
              waypoints=[(665, 1537)])
    page.edge("ap_sig", "ap_state", "", flow)

    # -------------------------------------------------------------- execute
    p4 = phase("p_exec", "4 &nbsp;WRITE &mdash; RemediationService.ExecuteAsync(taskId, ct)",
               720, 150, 700, 1010)

    page.node("ex_lic", "control.RequiredLicence &sube; tenant.Skus ?", 30, 44, 640, 62,
              D.decision(11), parent=p4)
    page.node("ex_lic_no", D.card("refuse &mdash; Gate 5", [
        "ServiceEscalationService.RaiseAsync(finding, \"missing SKU\")",
        "&rarr; Pax8McpClient.CreateQuoteAsync(sku, seats)",
        "an approved task still cannot execute; the gap becomes a",
        "commercial action in the roadmap, not a failed technical task",
    ], mono_lines=True, line_size=9), 30, 128, 640, 82, D.box(D.FAILC), parent=p4)
    page.node("ex_appr", "approval satisfied for this task ?", 30, 234, 640, 62,
              D.decision(11), parent=p4)
    page.node("ex_win", "inside the tenant's maintenance window ?", 30, 318, 640, 62,
              D.decision(11), parent=p4)
    page.node("ex_queue", D.card("stay queued in the RemediationBatch", [
        "MaintenanceWindowWorker picks it up when the window opens",
    ], line_size=9), 30, 402, 640, 52, D.box(D.WARN), parent=p4)
    page.node("ex_snap", D.card("SnapshotService.CaptureAsync(task, ct)", [
        "1 run the control's Snapshot action, or its Audit action, <u>now</u> &mdash;",
        "&nbsp;&nbsp; the settings the fix is about to change are re-read, never cached",
        "2 ConfigurationSnapshot { Payload = flat JSON of those settings }",
        "3 Sha256 = SHA256(canonical(Payload))",
        "4 persist before a single write leaves the process",
    ], mono_lines=True, line_size=9), 30, 476, 640, 104, D.box(D.APP), parent=p4)
    page.node("ex_write", D.card("executor.ExecuteAsync(remediate payload, DryRun = false)", [
        "the payload is the <u>same rendered text</u> the approver signed",
        "PowerShell: child process, secret in the environment, hard timeout",
        "Graph / ARM: the write method the descriptor names",
    ], mono_lines=True, line_size=9), 30, 604, 640, 84, D.box(D.EXEC), parent=p4)
    page.node("ex_rec", D.card("RemediationExecution { Kind = Execute }", [
        "Success, Output, Transcript, DurationMs, ExecutedBy, ExecutedAt",
        "task.Status = Executed",
    ], mono_lines=True, line_size=9), 30, 712, 640, 66, D.box(D.APP), parent=p4)
    page.node("ex_fail", D.card("execution failed", [
        "task.Status = Failed &bull; finding stays Open &bull; the wave continues:",
        "per-task isolation means one failure never aborts the rest",
        "the snapshot is retained, so a rollback is still possible",
    ], line_size=9), 30, 802, 640, 74, D.box(D.FAILC), parent=p4)
    page.node("ex_note", D.card("Why the snapshot comes first", [
        "Snapshots are the rollback contract. Before any write, the agent re-reads the settings the "
        "fix is about to change and stores them with a SHA-256 hash. Rollback replays the control's "
        "rollback payload with those captured values substituted, and refuses to run if the hash no "
        "longer matches the stored state.",
    ], line_size=10), 30, 896, 640, 92, D.note(10), parent=p4)

    def port(ex, ey, nx, ny):
        return (f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
                f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;")

    # free channels inside a phase group: children are inset 30 px, so the
    # strip between the child edge and the group edge carries the main chain
    # past any side box
    right_b, left_b = 1405, 735

    page.edge("ap_state", "ex_lic", "task.Status = Approved",
              D.edge(D.C_REMED, extra=port(1, 0.5, 0, 0.5)),
              waypoints=[(700, 1803), (700, 225)])
    page.edge("ex_lic", "ex_lic_no", "no", bad)
    page.edge("ex_lic", "ex_appr", "yes", D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)),
              waypoints=[(right_b, 225)])
    page.edge("ex_appr", "ex_win", "yes", ok)
    page.edge("ex_win", "ex_queue", "no", D.edge(D.C_CATALOG))
    page.edge("ex_win", "ex_snap", "yes / no window required",
              D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)), waypoints=[(right_b, 499)])
    page.edge("ex_snap", "ex_write", "", flow)
    page.edge("ex_write", "ex_rec", "success", ok)
    page.edge("ex_write", "ex_fail", "failure",
              D.edge("#b85450", extra=port(0, 0.5, 0, 0.5)), waypoints=[(left_b, 796)])

    # --------------------------------------------------------------- verify
    p5 = phase("p_verify", "5 &nbsp;VERIFY &mdash; the tenant, not the agent, decides",
               720, 1200, 700, 300, "#82b366")

    page.node("v_scan", D.card("AssessmentService.RunForControlAsync(tenantId, controlId)", [
        "AssessmentKind.Verification &mdash; a targeted re-scan of this control only,",
        "through exactly the same audit action, executor and assertion rules",
    ], mono_lines=True, line_size=9), 30, 44, 640, 74, D.box(D.APP), parent=p5)
    page.node("v_pass", "verification ControlResult.Outcome ?", 30, 140, 640, 62,
              D.decision(11, D.PASS), parent=p5)
    page.node("v_ok", D.card("Pass &rarr; Finding.Status = Verified", [
        "task.Status = Verified &bull; audit entry RemediationExecuted",
        "posture score moves on the next scan for a defensible reason",
    ], line_size=9), 30, 226, 310, 62, D.box(D.PASS), parent=p5)
    page.node("v_bad", D.card("Fail &rarr; finding stays Open", [
        "the fix did not take; rollback is available and the",
        "task is visible as Failed",
    ], line_size=9), 360, 226, 310, 62, D.box(D.FAILC), parent=p5)

    page.edge("ex_rec", "v_scan", "",
              D.edge(D.C_REMED, extra=port(1, 0.5, 1, 0.5)),
              waypoints=[(right_b, 896), (right_b, 1281)])
    page.edge("v_scan", "v_pass", "", flow)
    page.edge("v_pass", "v_ok", "Pass", ok)
    page.edge("v_pass", "v_bad", "Fail", bad)

    # ------------------------------------------------------------- rollback
    p6 = phase("p_rb", "6 &nbsp;ROLL BACK &mdash; RemediationService.RollbackAsync(taskId, ct)",
               720, 1540, 700, 620)

    page.node("rb_start", D.card("CISO or engineer requests a rollback", [
        "[Authorize(Roles = \"Ciso,Engineer\")] &bull; always an audit entry",
    ], mono_lines=True, line_size=9), 30, 44, 640, 56, D.box(D.UI), parent=p6)
    page.node("rb_has", "control publishes a Rollback action ?", 30, 122, 640, 62,
              D.decision(11), parent=p6)
    page.node("rb_none", D.card("non-reversible &mdash; and the approver was told up front", [
        "controls whose state is a list rather than a set of scalars omit the rollback action; "
        "the preview marks the change non-reversible instead of failing here, when it matters",
    ], line_size=9), 30, 206, 640, 74, D.box(D.WARN), parent=p6)
    page.node("rb_hash", "SnapshotService.VerifyAsync &mdash; SHA-256 still matches live state ?",
              30, 302, 640, 70, D.decision(10), parent=p6)
    page.node("rb_drift", D.card("refuse &mdash; Gate 7 (snapshot integrity)", [
        "something else changed the setting since the snapshot was taken.",
        "Restoring a stale value would be a second unplanned change, so the",
        "rollback stops and asks for a fresh plan.",
    ], line_size=9), 30, 394, 640, 76, D.box(D.FAILC), parent=p6)
    page.node("rb_run", D.card("executor.ExecuteAsync(rollback payload)", [
        "ResolveTokens(rollback.Payload, snapshot):",
        "&nbsp;&nbsp; Set-OrganizationConfig -AuditDisabled {{AuditDisabled}}",
        "&nbsp;&nbsp; &rarr; the captured value, through the same executor that",
        "&nbsp;&nbsp;&nbsp;&nbsp; made the change",
    ], mono_lines=True, line_size=9), 30, 486, 640, 90, D.box(D.EXEC), parent=p6)

    page.edge("v_bad", "rb_start", "", flow_d)
    page.edge("rb_start", "rb_has", "", flow)
    page.edge("rb_has", "rb_none", "no", bad)
    page.edge("rb_has", "rb_hash", "yes",
              D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)), waypoints=[(right_b, 1693)])
    page.edge("rb_hash", "rb_drift", "no", bad)
    page.edge("rb_hash", "rb_run", "yes",
              D.edge("#2d7d33", extra=port(1, 0.5, 1, 0.5)), waypoints=[(right_b, 1877)])
    page.edge("rb_run", "v_scan", "re-verify through the same targeted re-scan",
              D.edge(D.C_REMED, dashed=True,
                     extra="exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;"),
              waypoints=[(1500, 1900), (1500, 1290)])

    # ----------------------------------------------------------- gate ladder
    col = D.Stack(150, gap=26)


    page.flow_node("ladder", D.card(
        "The safety model &mdash; gate, rule, and where it lives",
        [
            "<b>1 &nbsp;First remediation</b> &nbsp;The first fix on any tenant always stops at the human gate,",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; whatever its severity. &nbsp;<i>AgentPolicyOptions.RequireApprovalOnFirstRemediation</i>",
            "<b>2 &nbsp;Severity threshold</b> &nbsp;Medium and above requires a signature. &nbsp;<i>ApprovalThreshold</i>",
            "<b>3 &nbsp;Multi-signature</b> &nbsp;Critical impact or a destructive action requires two <u>distinct</u>",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; approvers. &nbsp;<i>MultiSignatureThreshold</i>",
            "<b>4 &nbsp;Large blast radius</b> &nbsp;Above 250 impacted objects a second approver is added",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; automatically. &nbsp;<i>LargeBlastRadiusThreshold</i>",
            "<b>5 &nbsp;Licence gate</b> &nbsp;A control needing an SKU the tenant lacks can never execute,",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; approved or not. &nbsp;<i>RemediationService.ExecuteAsync</i>",
            "<b>6 &nbsp;Dry run</b> &nbsp;Where no <span style='font-family:Courier New'>-WhatIf</span> variant is published, the rehearsal renders the",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; payload rather than guessing at a safe subset of it. &nbsp;<i>PowerShellExecutor, HttpApiExecutor</i>",
            "<b>7 &nbsp;Snapshot integrity</b> &nbsp;Rollback refuses to restore a state whose hash no longer",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; matches. &nbsp;<i>RemediationService.RollbackAsync</i>",
            "<b>8 &nbsp;Timeout</b> &nbsp;Every payload runs in a child process with a hard kill. &nbsp;<i>PowerShellExecutor</i>",
            "<b>9 &nbsp;Maintenance window</b> &nbsp;Batch waves execute only inside the tenant's window.",
            "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <i>MaintenanceWindowWorker</i>",
            "<b>10 Per-task isolation</b> &nbsp;One failure in a wave does not abort the rest.",
        ], line_size=11), 1780, col, 1330, D.box(D.GATE, fontsize=12))

    page.flow_node("tier", D.card("Impact tier is derived, not declared", [
        "It combines the control's severity with whether the workbook's <b>User impact</b> column says "
        "anything other than \"No Impact\", and is forced to <b>Critical</b> for a destructive action.",
        "<hr size='1'/>tier &rarr; how many signatures &bull; whether a dry run is mandatory &bull; whether the "
        "change needs a maintenance window &bull; where the fix sits in the roadmap",
    ], line_size=11), 1780, col, 1330, D.box(D.APP, fontsize=11))

    page.flow_node("sig_matrix", D.card("Signature count &mdash; worked examples", [
        "<b>Low</b>, no user impact, 3 objects, tenant has remediated before &rarr; <b>0 signatures</b> (auto)",
        "<b>Medium</b>, no user impact, 12 objects &rarr; <b>1 signature</b> (gate 2)",
        "<b>High</b>, user impact \"Users must re-authenticate\", 40 objects &rarr; <b>1 signature</b>",
        "<b>Critical</b> or destructive, any size &rarr; <b>2 distinct approvers</b> (gate 3)",
        "<b>High</b>, 900 impacted mailboxes &rarr; <b>2 approvers</b> &mdash; gate 4 added the second one",
        "Any severity, <u>first</u> remediation on the tenant &rarr; <b>human gate</b> regardless (gate 1)",
    ], line_size=11), 1780, col, 1330, D.box(D.NEUTRAL, fontsize=11))

    page.flow_node("batch", D.card("RemediationBatch &mdash; waves inside a maintenance window", [
        "RemediationController.QueueBatch(tenantId, taskIds, windowId)",
        "MaintenanceWindowWorker.ExecuteAsync &mdash; PeriodicTimer(1 min)",
        "&nbsp;&nbsp; DueBatchesAsync(now) &rarr; batches whose window is open",
        "&nbsp;&nbsp; foreach task &rarr; RemediationService.ExecuteAsync(taskId)",
        "&nbsp;&nbsp; try / catch <u>per task</u> &mdash; zero unplanned downtime means one",
        "&nbsp;&nbsp; failed task cannot take the wave with it",
        "&nbsp;&nbsp; EstimatedSeconds feeds window planning, so a wave that will",
        "&nbsp;&nbsp; not fit is not started",
    ], mono_lines=True, line_size=10), 1780, col, 1330, D.box(D.WORKER, fontsize=11))

    page.flow_node("audit_trail", D.card("What the audit chain records for one fix", [
        "PlanCreated &rarr; DryRunCompleted &rarr; ApprovalRequested &rarr; ApprovalSigned (per signer)",
        "&rarr; SnapshotCaptured (with the hash) &rarr; RemediationExecuted &rarr; VerificationCompleted",
        "&rarr; RollbackExecuted (when it happens)",
        "<hr size='1'/>Each entry carries the actor, the correlation id, the rendered payload and the "
        "SHA-256 of the previous entry. <b>AuditLogService.VerifyChainAsync()</b> reports the first "
        "broken link; production mirrors the same records into Purview.",
    ], line_size=11), 1780, col, 1330, D.box(D.EVAL, fontsize=11))

    page.flow_node("mvp", D.card("Deliberate MVP boundary &mdash; the agent is deterministic", [
        "<b>PolicyDrivenRemediationAgent</b> is rules-based and auditable. An LLM reasoner can replace it "
        "behind <b>IRemediationAgent</b> without changing the pipeline or the safety gates &mdash; which is "
        "the right order to do it in, because the gates are what make a non-deterministic planner "
        "acceptable.",
    ], line_size=11), 1780, col, 1330, D.note(11))

    page.flow_node("noreverse", D.card("Rollback payload contract", [
        "Rollback payloads reference the <u>snapshot's</u> captured values by name:",
        "<span style='font-family:Courier New'>Set-CsTeamsClientConfiguration -Identity Global -AllowDropBox {{AllowDropBox}} -AllowBox {{AllowBox}}</span>",
        "The snapshot is the audit action's own output, so its top-level properties are exactly the "
        "names available as tokens. That is why audit payloads for reversible controls should return a "
        "<b>flat object of the settings the fix changes</b>.",
    ], line_size=11), 1780, col, 1330, D.box(D.EXEC, fontsize=11))

    page.flow_node("accept", D.card("A control is not done until this has been observed", [
        "1 plan it &nbsp; 2 dry-run it &nbsp; 3 execute it &nbsp; 4 confirm the verification re-scan flips it to "
        "<b>Verified</b> &nbsp; 5 roll it back &nbsp; 6 confirm it returns to <b>Open</b>.",
        "In Simulation mode this whole sequence runs with no tenant at all, which is what makes it a "
        "CI test rather than a demo script.",
    ], line_size=11), 1780, col, 1330, D.box(D.WARN, fontsize=11))

    return page
