"""Page 2 - baseline / verification scan, low-level control flow."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("Scan flow (low level)", width=3080, height=2560)

    page.text("Assessment flow &mdash; every branch, every function",
              40, 18, 1500, 32, D.title(23))
    page.text(
        "Outer chain: <b>AssessmentsController &rarr; IScanQueue &rarr; ScanWorker &rarr; AssessmentService.RunAsync</b>. "
        "Middle column: the per-control body that runs 8-at-a-time. Right column: the per-assertion body. "
        "Every red branch is an outcome that is <i>excluded</i> from the posture score rather than counted as a pass.",
        40, 52, 1900, 50, D.subtitle(12))

    # ------------------------------------------------------------ outer flow
    x, w = 60, 440
    page.node("s_start", "Engineer clicks <b>Run baseline scan</b>", x, 150, w, 46,
              D.terminator(D.UI))
    page.node("s_ctrl", D.card("AssessmentsController.Run(tenantId, TargetLevel)", [
        "[Authorize(Roles = \"Engineer,Ciso\")]",
        "validate tenant + target level (L1 | L2)",
        "reject when a scan is already Running for the tenant",
    ], mono_lines=True), x, 226, w, 100, D.box(D.UI))
    page.node("s_queue", D.card("IScanQueue.Enqueue(ScanRequest)", [
        "new ScanRequest(TenantId, TargetLevel,",
        "&nbsp;&nbsp; AssessmentKind.Baseline, ControlId: null)",
        "returns 302 &mdash; the request thread is now free",
    ], mono_lines=True), x, 356, w, 96, D.box(D.WORKER))
    page.node("s_worker", D.card("ScanWorker.ExecuteAsync(stoppingToken)", [
        "await foreach (req in queue.ReadAllAsync(ct))",
        "using var scope = provider.CreateScope()",
        "svc = scope.GetRequiredService&lt;IAssessmentService&gt;()",
    ], mono_lines=True), x, 482, w, 96, D.box(D.WORKER))
    page.node("s_run", D.card("AssessmentService.RunAsync(req, ct)", [
        "assessment = new Assessment {",
        "&nbsp;&nbsp; TenantId, Kind, TargetLevel,",
        "&nbsp;&nbsp; Status = Running, StartedAt = now }",
        "SaveChangesAsync(ct)",
    ], mono_lines=True), x, 608, w, 110, D.box(D.APP))
    page.node("s_audit1", D.card("AuditLogService.AppendAsync(AssessmentStarted)", [
        "Hash = SHA256(PreviousHash + canonical(entry))",
    ], mono_lines=True), x, 748, w, 70, D.box(D.EVAL))
    page.node("s_load", D.card("LoadControlsAsync(benchmark, enabled: true)", [
        "ControlDefinitions",
        "&nbsp;&nbsp;.Include(c =&gt; c.Actions).ThenInclude(a =&gt; a.AssertionRules)",
        "&nbsp;&nbsp;.Where(c =&gt; c.Enabled &amp;&amp; c.Benchmark == benchmark)",
        "&nbsp;&nbsp;.OrderBy(c =&gt; c.Id)&nbsp;&nbsp;<i>// monotonic key, not DateTimeOffset</i>",
    ], mono_lines=True), x, 848, w, 110, D.box(D.APP))
    page.node("s_fan", D.card("Parallel.ForEachAsync(controls, options, EvaluateControlAsync)", [
        "MaxDegreeOfParallelism = ScanOptions.MaxConcurrency (8)",
        "executors are stateless and never touch the DbContext,",
        "so the fan-out needs no locking",
    ], mono_lines=True), x, 988, w, 100, D.box(D.APP))

    page.node("s_persist", D.card("PersistResultsAsync(ControlResult[])", [
        "AddRange + SaveChangesAsync on the calling thread,",
        "once the whole wave has completed",
        "ControlResult rows are immutable evidence",
    ], mono_lines=True), x, 1560, w, 100, D.box(D.APP))
    page.node("s_findings", D.card("UpsertFindingsAsync(results)", [
        "<b>Fail</b> &rarr; existing open Finding? refresh evidence :",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; raise Finding { Status = Open }",
        "<b>Fail</b> on a Verified finding &rarr; <u>reopen the same row</u>",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; (never a duplicate)",
        "<b>Pass</b> &rarr; close the finding as Verified",
        "<b>Error / Manual / Skipped</b> &rarr; leave the finding untouched",
    ], mono_lines=True), x, 1690, w, 140, D.box(D.APP))
    page.node("s_score", D.card("PostureScoreCalculator.Compute(results)", [
        "posture, ByDomain(), ByNistFunction()",
        "written onto the Assessment row",
    ], mono_lines=True), x, 1860, w, 80, D.box(D.EVAL))
    page.node("s_done", D.card("Assessment.Status = Completed", [
        "CompletedAt, PostureScore, counts by outcome",
    ], mono_lines=True), x, 1970, w, 66, D.box(D.APP))
    page.node("s_audit2", D.card("AuditLogService.AppendAsync(AssessmentCompleted)", [
        "the compliance evidence is now a by-product of the work",
    ], mono_lines=True), x, 2066, w, 70, D.box(D.EVAL))
    page.node("s_end", "<b>GET Status(id) &rarr; Completed</b> &mdash; the page loads the assessment detail",
              x, 2166, w, 56, D.terminator(D.PASS))

    chain = ["s_start", "s_ctrl", "s_queue", "s_worker", "s_run", "s_audit1", "s_load", "s_fan"]
    for a, b in zip(chain, chain[1:]):
        page.edge(a, b, "", D.edge(D.C_SCAN))
    tail = ["s_persist", "s_findings", "s_score", "s_done", "s_audit2", "s_end"]
    for a, b in zip(tail, tail[1:]):
        page.edge(a, b, "", D.edge(D.C_SCAN))

    # ------------------------------------------------- per-control loop group
    gx, gy, gw, gh = 580, 150, 800, 1400
    loop = page.node("loop_ctl",
                     "loop &mdash; EvaluateControlAsync(control, ct) &nbsp;&bull;&nbsp; 8 controls at a time",
                     gx, gy, gw, gh, D.group("#ffffff", "#82b366", 12))

    def n(ident, label, lx, ly, lw, lh, style):
        return page.node(ident, label, lx, ly, lw, lh, style, parent=loop)

    n("b_action", D.card("action = control.Actions.Single(a =&gt; a.Kind == Audit)", [
        "carries Executor, Module, Payload, Parameters,",
        "RequiredScopes, AssertionLogic, AssertionRules[]",
    ], mono_lines=True), 40, 44, 400, 76, D.box(D.APP))
    n("d_level", "control.Level &gt; tenant.TargetLevel ?", 40, 150, 400, 70, D.decision(11))
    n("o_skip", D.card("Outcome = <b>Skipped</b>", [
        "Reason = \"L2 control, tenant target is L1\"",
        "excluded from the score, still visible",
    ], line_size=9), 500, 152, 262, 66, D.box(D.NEUTRAL))

    n("b_reg", D.card("executor = registry.For(action.Executor)", [
        "PowerShell | MicrosoftGraph | AzureRest |",
        "AzureResourceGraph | HttpApi | Manual",
    ], mono_lines=True), 40, 250, 400, 74, D.box(D.EXEC))
    n("d_avail", "executor.IsAvailableAsync(ct) ?", 40, 354, 400, 70, D.decision(11))
    n("o_err1", D.card("Outcome = <b>Error</b>", [
        "\"connector unavailable / consent missing\"",
        "surfaced on the connector health panel",
    ], line_size=9), 500, 356, 262, 66, D.box(D.FAILC))

    n("b_render", D.card("payload = ParameterRenderer.Render(action.Payload, action.Parameters)", [
        "{{token}} substitution, then the runtime allow-list",
        "(PowerShell: no ; | &amp; ` or newline in a value)",
    ], mono_lines=True), 40, 454, 400, 80, D.box(D.APP))
    n("b_run", D.card("result = executor.ExecuteAsync(request)", [
        "ExecutionRequest { Tenant, Action, payload,",
        "&nbsp;&nbsp; Parameters, Mode = Live | Simulation,",
        "&nbsp;&nbsp; DryRun = false, TimeoutSeconds, Module }",
    ], mono_lines=True), 40, 564, 400, 90, D.box(D.EXEC))
    n("d_ok", "result.Success ?", 40, 684, 400, 70, D.decision(11))
    n("o_err2", D.card("Outcome = <b>Error</b>", [
        "non-zero exit, stderr, or the hard timeout killed",
        "the child process tree &mdash; transcript retained",
    ], line_size=9), 500, 686, 262, 66, D.box(D.FAILC))
    n("d_json", "trailing JSON document parsed ?", 40, 784, 400, 70, D.decision(11))
    n("o_err3", D.card("Outcome = <b>Error</b>", [
        "\"output was not JSON\" &mdash; usually a Format-List",
        "payload; the importer rewrites <i>| fl</i> for this reason",
    ], line_size=9), 500, 786, 262, 66, D.box(D.FAILC))
    n("d_rules", "action.AssertionRules.Any() ?", 40, 884, 400, 70, D.decision(11))
    n("o_man", D.card("Outcome = <b>Manual</b>", [
        "no rules yet, or ManualExecutor &rarr; stays in the",
        "roadmap as human work instead of a silent pass",
    ], line_size=9), 500, 886, 262, 66, D.box(D.WARN))
    n("b_eval", D.card("AssertionEvaluator.Evaluate(json, action.AssertionRules, action.AssertionLogic)", [
        "&rarr; AssertionOutcome { Outcome, Reason, RequiredAction }",
    ], mono_lines=True), 40, 984, 400, 70, D.box(D.EVAL))
    n("b_result", D.card("ControlResult &mdash; immutable evidence for this control", [
        "AssessmentId, ControlDefinitionId, Outcome,",
        "Reason&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; <i>// rendered failure message</i>",
        "RequiredAction&nbsp;&nbsp;<i>// the rule's hint</i>",
        "EvidenceJson&nbsp;&nbsp;&nbsp;&nbsp;<i>// exactly what the tenant returned</i>",
        "Transcript&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// the exact command that ran</i>",
        "DurationMs, ExecutedAt, ExecutionType, Mode",
        "CategoryId&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// results group by category on screen</i>",
    ], mono_lines=True), 40, 1094, 722, 170, D.box(D.APP))
    n("b_note", D.card("Why the branches matter", [
        "Error and Manual are <u>not</u> failures and <u>not</u> passes: they leave the score's "
        "denominator untouched and are reported separately. Skipped keeps an out-of-scope control "
        "visible without moving the number.",
    ], line_size=10), 40, 1284, 722, 88, D.note(10))

    seq = [("b_action", "d_level"), ("d_level", "b_reg"), ("b_reg", "d_avail"),
           ("d_avail", "b_render"), ("b_render", "b_run"), ("b_run", "d_ok"),
           ("d_ok", "d_json"), ("d_json", "d_rules"), ("d_rules", "b_eval"),
           ("b_eval", "b_result")]
    labels = {("d_level", "b_reg"): "no", ("d_avail", "b_render"): "yes",
              ("d_ok", "d_json"): "yes", ("d_json", "d_rules"): "yes",
              ("d_rules", "b_eval"): "yes"}
    for a, b in seq:
        page.edge(a, b, labels.get((a, b), ""), D.edge(D.C_SCAN))
    for d, o in (("d_level", "o_skip"), ("d_avail", "o_err1"), ("d_ok", "o_err2"),
                 ("d_json", "o_err3"), ("d_rules", "o_man")):
        no = "yes" if d == "d_level" else "no"
        page.edge(d, o, no, D.edge(D.C_REMED))
        page.edge(o, "b_result", "", D.edge(D.C_REMED, dashed=True,
                                            extra="exitX=0.5;exitY=1;exitDx=0;exitDy=0;"))

    page.edge("s_fan", "b_action", "for each enabled control", D.edge(D.C_SCAN))
    page.edge("b_result", "s_persist", "collected results", D.edge(
        D.C_SCAN, extra="exitX=0;exitY=0.9;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;"))

    # ----------------------------------------------- per-assertion loop group
    ax, ay, aw, ah = 1440, 690, 760, 700
    aloop = page.node("loop_rule",
                      "loop &mdash; each AssertionRule on the action",
                      ax, ay, aw, ah, D.group("#ffffff", "#9673a6", 12))

    def m(ident, label, lx, ly, lw, lh, style):
        return page.node(ident, label, lx, ly, lw, lh, style, parent=aloop)

    m("r_resolve", D.card("node = JsonPathResolver.Resolve(root, rule.Path)", [
        "\"\" &bull; Prop &bull; a.b.c &bull; value[0].state &bull;",
        "value[*].properties.httpsOnly &bull; [*].AuditEnabled",
        "a 1-item array from PowerShell is unwrapped",
    ], mono_lines=True), 30, 44, 400, 86, D.box(D.EVAL))
    m("r_found", "path resolved ?", 30, 156, 400, 66, D.decision(11))
    m("r_missing", D.card("rule fails", [
        "a missing path fails every value comparison &mdash;",
        "the tenant not returning the property is never",
        "allowed to become a pass",
    ], line_size=9), 480, 152, 250, 76, D.box(D.FAILC))
    m("r_op", D.card("OperatorRegistry[rule.Operator].Apply(actual, rule.Expected, rule.Secondary)", [
        "Equals &bull; AllEqual / AnyEqual &bull; IsTrue / IsFalse &bull;",
        "Contains &bull; GreaterThan&hellip; &bull; Between &bull; IsEmpty &bull;",
        "Regex (2 s timeout) &bull; Count* &bull; Exists / NotExists",
    ], mono_lines=True), 30, 252, 400, 90, D.box(D.EVAL))
    m("r_logic", "AssertionLogic&nbsp; All: every rule passed?<br/>Any: at least one?",
      30, 368, 400, 80, D.decision(10))
    m("r_pass", D.card("Outcome = <b>Pass</b>", [
        "counts toward the numerator and the denominator",
    ], line_size=9), 30, 480, 400, 60, D.box(D.PASS))
    m("r_fail", D.card("Outcome = <b>Fail</b>", [
        "Reason = FailureMessageFormatter.Format(rule.FailureMessage,",
        "&nbsp;&nbsp; actual, expected, secondary, path, count)",
        "RequiredAction = rule.Hint&nbsp;&nbsp;<i>// the concrete next step</i>",
        "&rarr; raises or refreshes a Finding after the wave",
    ], mono_lines=True, line_size=9), 30, 566, 700, 100, D.box(D.FAILC))

    page.edge("b_eval", "r_resolve", "per rule", D.edge(D.C_AUDIT, extra="exitX=1;exitY=0.5;exitDx=0;exitDy=0;"))
    for a, b, lab in (("r_resolve", "r_found", ""), ("r_found", "r_op", "yes"),
                      ("r_op", "r_logic", ""), ("r_logic", "r_pass", "satisfied")):
        page.edge(a, b, lab, D.edge("#9673a6"))
    page.edge("r_found", "r_missing", "no", D.edge(D.C_REMED))
    page.edge("r_missing", "r_logic", "", D.edge(D.C_REMED, dashed=True))
    page.edge("r_logic", "r_fail", "not satisfied", D.edge(D.C_REMED))

    # ------------------------------------------------------------------ notes
    nx, nw = 2260, 760
    page.node("n_score", D.card("Scoring &mdash; severity-weighted, not a control count", [
        "weight(control) = RiskWeight (1&ndash;10) &times; Severity (Low 1 &hellip; Critical 4)",
        "posture = 100 &times; &Sigma; weight(passed) &divide; &Sigma; weight(passed + failed)",
        "<hr size='1'/>Errored and manual controls are excluded from the denominator and "
        "surfaced separately. An unreachable control is not evidence of a failure, and it "
        "must not be quietly counted as a pass either.",
    ], line_size=10), nx, 150, nw, 150, D.box(D.EVAL))

    page.node("n_outcomes", D.card("Outcome &rarr; effect on the score", [
        "<b>Pass</b> &nbsp;&nbsp;&nbsp;&nbsp;numerator + denominator",
        "<b>Fail</b> &nbsp;&nbsp;&nbsp;&nbsp;denominator only; raises / refreshes a Finding",
        "<b>Error</b> &nbsp;&nbsp;excluded; reported separately",
        "<b>Manual</b> excluded; stays in the roadmap",
        "<b>Skipped</b> excluded &mdash; above the tier, or excluded from scope",
    ], line_size=10), nx, 330, nw, 130, D.box(D.NEUTRAL))

    page.node("n_nfr", D.card("How the &lt; 15 minute baseline NFR is met", [
        "&#8226; the scan runs on a hosted worker, so <b>POST Run</b> returns 302 at once and "
        "the page polls <b>Status(id)</b>",
        "&#8226; bounded concurrency (default 8) &times; ~1 s per PowerShell control &rarr; a "
        "500-control catalog completes in about a minute of wall time",
        "&#8226; per-action timeouts stop one hung tenant call from holding the wave",
        "&#8226; all writes happen once, on the calling thread, after the wave",
    ], line_size=10), nx, 490, nw, 160, D.note(10))

    page.node("n_target", D.card("Tier scope", [
        "A control above the tenant's tier, or in a category the Admin excluded, is recorded as "
        "<b>Skipped</b> with an explicit reason. It stays visible but does not move the score, so a "
        "tier upgrade changes the score for a defensible reason &mdash; and the skipped controls are "
        "exactly the upgrade conversation.",
    ], line_size=10), nx, 680, nw, 110, D.note(10))

    page.node("n_findings", D.card("Findings outlive assessments", [
        "A scan produces ControlResult rows, which are immutable evidence. A failure is promoted "
        "into a <b>Finding</b>, which persists across scans so the "
        "<b>Open &rarr; Approved &rarr; Remediated &rarr; Verified</b> lifecycle and its audit trail survive.",
        "A control that starts passing again closes its finding as <b>Verified</b>; a control that "
        "regresses <b>reopens the same finding</b> rather than creating a duplicate.",
    ], line_size=10), nx, 820, nw, 170, D.note(10))

    page.node("n_verify", D.card("The same flow is the verification re-scan", [
        "<b>RunForControlAsync(tenantId, controlId)</b> walks exactly this path for a single "
        "control after a remediation, which is why a fix can only be marked "
        "<b>Verified</b> by real evidence from the tenant &mdash; never by the agent asserting success.",
        "AssessmentKind = Verification keeps the two kinds of scan apart in the audit trail and "
        "in the posture history.",
    ], line_size=10), nx, 1020, nw, 150, D.box(D.APP))

    page.node("n_sim", D.card("Simulation mode runs the identical flow", [
        "With <b>TenantConnection.ExecutionMode = Simulation</b>, the same catalog payload runs in a "
        "real <b>pwsh</b> process against <b>tenant-seed.json</b>, so the whole loop is exercised end "
        "to end with no tenant: the scan fails, the fix changes the state, the verification "
        "re-scan passes, and the rollback puts the original value back.",
    ], line_size=10), nx, 1200, nw, 140, D.box(D.WARN))

    return page
