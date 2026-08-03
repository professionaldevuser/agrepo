"""Page 1 - AG ONE Safe end-to-end low-level architecture with functions.

Layout rules used on this page (they are what keep 60+ boxes readable):

* Nine horizontal swimlanes, one per architectural layer.
* A shared 9-column grid, so a box in lane N sits directly above the box it
  talks to in lane N+1 and the connector is a straight vertical line.
* Column 0 and the inter-column gaps at x=886 / 2502 / 2906 / 3310 are kept
  free of boxes: long connectors run down those channels instead of over cards.
* Horizontal runs of a connector happen in the gap between two lanes.
"""

from __future__ import annotations

import drawio_lib as D

# --- grid -------------------------------------------------------------------

LANE_X = 40
LANE_W = 3700
COL_W = 380
COL_GAP = 24
COL_STEP = COL_W + COL_GAP


def col(i: int) -> int:
    """Lane-local x of grid column i."""
    return 50 + i * COL_STEP


def span(k: int) -> int:
    """Width of a box spanning k grid columns."""
    return k * COL_STEP - COL_GAP


def absx(local_x: int) -> int:
    return LANE_X + local_x


# free vertical channels (absolute page x)
CH0 = absx(col(0) + COL_W // 2)   # 280  - column 0 channel
HW_A = 886                        # gap between col1 and col2
HW_C = 2502                       # gap between col5 and col6
HW_D = 2906                       # gap between col6 and col7
HW_E = 3310                       # gap between col7 and col8

# --- lanes ------------------------------------------------------------------

LANES = [
    ("ui", "Users, roles &amp; client", 150),
    ("web", "1. Web / API tier &mdash; AgOneSafe.Web (ASP.NET Core 8 MVC)", 200),
    ("worker", "2. Hosted background workers", 200),
    ("app", "3. Application tier &mdash; orchestration, agent policy &amp; safety gates (AgOneSafe.Application)", 560),
    ("eval", "4. Application tier &mdash; assertion evaluation, scoring &amp; immutable audit", 270),
    ("infra", "5. Infrastructure tier &mdash; persistence, catalog, secrets, tokens (AgOneSafe.Infrastructure)", 280),
    ("data", "6. Persistence &amp; secret stores", 220),
    ("exec", "7. Executor tier &mdash; IControlExecutor implementations (out-of-process / HTTP)", 400),
    ("ext", "8. Customer tenant &amp; external systems", 200),
]

LANE_TOP = 150
LANE_GAP = 34


def build() -> D.Page:
    page = D.Page("End-to-end (low level, with functions)", width=3800, height=3480)

    page.text(
        "AG ONE Safe &mdash; end-to-end low-level architecture",
        40, 18, 1700, 34, D.title(24),
    )
    page.text(
        "Every box names the type; every line under the rule names the method, option or column that does the work. "
        "Numbered connectors are the baseline-scan path (S1&hellip;S24); R-numbered connectors are the remediation path (R1&hellip;R16). "
        "Source: <i>AG ONE Safe &mdash; Solution Design</i> &amp; <i>Control Framework Specification</i>.",
        40, 54, 1900, 64, D.subtitle(12),
    )

    D.legend(page, 2060, 14, [
        (D.C_SCAN, "Baseline / verification scan path"),
        (D.C_REMED, "Remediation path (plan &rarr; execute &rarr; rollback)"),
        (D.C_CATALOG, "Catalog + workbook import path"),
        (D.C_AUDIT, "Immutable audit / evidence path"),
        (D.C_EXT, "Call into the customer tenant"),
        (D.C_SECRET, "Secret / token acquisition"),
        (D.C_UI, "Async response &amp; UI polling"),
        ("#9aa4ae", "Executor-type routing (fan-out)"),
    ], w=1700, cols=2, title_text="Legend", row_h=24)

    # ---------------------------------------------------------------- lanes
    lane_ids: dict[str, str] = {}
    y = LANE_TOP
    lane_bounds: dict[str, tuple[int, int]] = {}
    for key, label, h in LANES:
        ident = f"lane_{key}"
        page.lane(ident, label, LANE_X, y, LANE_W, h, D.lane(key))
        lane_ids[key] = ident
        lane_bounds[key] = (y, y + h)
        y += h + LANE_GAP

    def gap_y(upper: str, lower: str) -> int:
        return (lane_bounds[upper][1] + lane_bounds[lower][0]) // 2

    def top(key: str) -> int:
        return lane_bounds[key][0]

    L = lane_ids

    # ------------------------------------------------------------------ ui
    page.node("a_ciso", "Approver", 110, 18, 34, 62, D.actor(11), parent=L["ui"])
    page.node("a_eng", "Admin", 340, 18, 34, 62, D.actor(11), parent=L["ui"])
    page.node("a_aud", "AG ONE launch<br/>hand-off", 600, 18, 34, 62, D.actor(11), parent=L["ui"])

    page.node("browser", D.card(
        "Browser &mdash; Razor views",
        [
            "Antiforgery token on every POST",
            "Polls <b>GET /Assessments/Status/{id}</b> every 3 s while a scan runs",
            "Downloads evidence, gap analysis and audit exports",
        ],
    ), col(2), 20, span(1), 92, D.box(D.UI), parent=L["ui"])

    page.node("entra_signin", D.card(
        "Entra ID sign-in (OIDC)",
        [
            "Two roles only: <b>Admin</b> and <b>Approver</b>",
            "Identity, tenant and tier arrive from the AG ONE hand-off",
            "An Admin cannot approve their own agentic request",
            "<span style='font-family:Courier New'>[Authorize(Roles = &hellip;)]</span> on every controller action",
            "Approver identity is the signature identity",
        ],
    ), col(3), 20, span(1), 92, D.box(D.UI), parent=L["ui"])

    page.node("ui_note", D.card(
        "Read path is safe by default",
        [
            "No controller writes to a customer tenant. Scans are read-only; every write is a "
            "RemediationTask that has passed the gate chain in lane 3 and is executed by an executor in lane 7.",
        ],
    ), col(4), 20, span(2), 92, D.note(10), parent=L["ui"])

    # ----------------------------------------------------------------- web
    CY, CH = 44, 136
    page.node("c_tenants", D.card("TenantsController &mdash; onboarding", [
        "GET&nbsp; Index()&nbsp;&nbsp;<i>// [Authorize(Admin)]</i>",
        "POST StartConnector(tenantId, workloads[])",
        "GET&nbsp; ConsentRequest(tenantId) &rarr; URL + script",
        "POST ConsentCallback(state, adminConsent)",
        "POST RunHealthChecks(tenantId)",
        "POST SetExecutionMode(id, Live|Simulation)",
        "GET&nbsp; Detail(id) &rarr; connectors + posture",
    ], sub="connector + admin consent", mono_lines=True), col(0), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_assess", D.card("AssessmentsController", [
        "POST Run(tenantId, TargetLevel) &rarr; 302",
        "GET&nbsp; Status(assessmentId) &rarr; JSON",
        "GET&nbsp; Detail(assessmentId)",
        "GET&nbsp; Evidence(controlResultId)",
        "GET&nbsp; Export(assessmentId, csv|json)",
    ], sub="scan entry point", mono_lines=True), col(1), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_find", D.card("ResultsController &mdash; pass / fail + why", [
        "GET Index(tenantId, category, type, status)",
        "GET Detail(findingId) &rarr; reason + evidence",
        "GET Roadmap(tenantId) &rarr; ranked by risk",
        "GET Advisory(findingId) &rarr; AI guidance",
    ], sub="results + gap analysis", mono_lines=True), col(2), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_remed", D.card("RemediationController", [
        "POST Request(findingId, Advisory|Agentic)",
        "POST DryRun(taskId)&nbsp;&nbsp;<i>// agentic only</i>",
        "POST RequestApproval(taskId)",
        "POST Execute(taskId)",
        "POST Rollback(taskId)",
        "POST AcceptAdvisory(findingId, Accepted|Deferred)",
    ], sub="advisory (T2+) and agentic (T3)", mono_lines=True), col(3), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_appr", D.card("ApprovalsController", [
        "GET&nbsp; Pending()&nbsp;&nbsp;<i>// [Authorize(Approver)]</i>",
        "POST Decide(requestId, Approved|Rejected,",
        "&nbsp;&nbsp;&nbsp;&nbsp; comment)",
        "GET&nbsp; Detail(requestId) &rarr; plan + signatures",
    ], sub="human in the loop &mdash; agentic only", mono_lines=True), col(4), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_reports", D.card("ReportsController", [
        "POST Generate(tenantId, from, to, category?)",
        "GET&nbsp; Status(reportId)",
        "GET&nbsp; Download(reportId) &rarr; PDF | XLSX | JSON",
        "GET&nbsp; Posture(tenantId) / NistCoverage(tenantId)",
    ], sub="generate + download", mono_lines=True), col(5), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_cat", D.card("ControlsController &mdash; the library", [
        "GET&nbsp; Index(category, type, tier, framework)",
        "GET&nbsp; Scope(tenantId) &rarr; controls in the tier",
        "POST SetScope(tenantId, exclusions[])",
        "POST LoadPacks()&nbsp;&nbsp;<i>// platform admin</i>",
        "POST ImportWorkbook(IFormFile xlsx)",
    ], sub="117 controls, shared across tenants", mono_lines=True), col(6), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("c_audit", D.card("AuditController", [
        "GET&nbsp; Index(page, from, to)",
        "POST VerifyChain() &rarr; first broken link",
        "GET&nbsp; Export(from, to)",
    ], sub="append-only evidence", mono_lines=True), col(7), CY, span(1), CH,
        D.box(D.UI), parent=L["web"])

    page.node("web_note", D.card("Cross-cutting web concerns", [
        "&#8226; Role gate on every action",
        "&#8226; Antiforgery on every POST",
        "&#8226; DTO validation before the app tier",
        "&#8226; Correlation id per request, carried into the audit entry",
        "&#8226; Long work is queued, never done in the request",
    ]), col(8), CY, span(1), CH, D.note(10), parent=L["web"])

    # -------------------------------------------------------------- workers
    WY, WH = 40, 140
    page.node("q_scan", D.card("IScanQueue", [
        "Channel&lt;ScanRequest&gt;(capacity: 100)",
        "Enqueue(ScanRequest)",
        "IAsyncEnumerable&lt;ScanRequest&gt; ReadAllAsync(ct)",
        "record ScanRequest(TenantId, TargetLevel,",
        "&nbsp;&nbsp; AssessmentKind Baseline|Verification, ControlId?)",
    ], sub="in-memory work queue", mono_lines=True), col(0), WY, span(1), WH,
        D.box(D.WORKER), parent=L["worker"])

    page.node("w_scan", D.card("ScanWorker : BackgroundService", [
        "ExecuteAsync(stoppingToken)",
        "await foreach (req in queue.ReadAllAsync(ct))",
        "&nbsp;&nbsp; using var scope = provider.CreateScope()",
        "&nbsp;&nbsp; &rarr; IAssessmentService.RunAsync(req, ct)",
        "catch &rarr; Assessment.Status = Failed + audit entry",
    ], sub="hosted service", mono_lines=True), col(1), WY, span(1), WH,
        D.box(D.WORKER), parent=L["worker"])

    page.node("w_win", D.card("MaintenanceWindowWorker : BackgroundService", [
        "ExecuteAsync(ct) &mdash; PeriodicTimer(00:01:00)",
        "DueBatchesAsync(now) &rarr; RemediationBatch[]",
        "foreach task &rarr; RemediationService.ExecuteAsync(id)",
        "per-task try/catch: one failure never aborts the wave",
        "window overrun &rarr; remaining tasks stay queued",
    ], sub="hosted service", mono_lines=True), col(2), WY, span(1), WH,
        D.box(D.WORKER), parent=L["worker"])

    page.node("nfr_note", D.card("Why the scan is queued (NFR: baseline &lt; 15 min)", [
        "<b>POST /Assessments/Run</b> returns 302 immediately and the page polls "
        "<b>Status(id)</b>; the scan itself runs on the hosted worker.",
        "Bounded fan-out (default 8) &times; ~1 s per PowerShell control &rarr; a 500-control "
        "catalog finishes in about a minute of wall time.",
    ]), col(5), WY, span(2), WH, D.note(10), parent=L["worker"])

    page.node("conc_note", D.card("Why the fan-out is safe", [
        "ScanOptions.MaxConcurrency = 8 &rarr; Parallel.ForEachAsync.",
        "Executors are stateless and never touch the DbContext, so nothing races; "
        "every write happens on the calling thread once the wave completes.",
        "Per-action timeouts stop one hung tenant call from holding the wave.",
    ]), col(7), WY, span(2), WH, D.note(10), parent=L["worker"])

    # ------------------------------------------------------------------ app
    AY, AH = 44, 250          # row 1
    AY2, AH2 = 330, 200       # row 2

    page.node("svc_assess", D.card("AssessmentService : IAssessmentService", [
        "<b>RunAsync(ScanRequest, ct) &rarr; AssessmentResultDto</b>",
        "&nbsp;1 LoadControlsAsync(benchmark, enabled: true)",
        "&nbsp;&nbsp;&nbsp; &mdash; definitions + actions + assertion rules",
        "&nbsp;2 Assessment { Status = Running, StartedAt }",
        "&nbsp;3 audit.AppendAsync(AssessmentStarted)",
        "&nbsp;4 Parallel.ForEachAsync(controls, dop: 8,",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; EvaluateControlAsync)",
        "&nbsp;5 PersistResultsAsync(ControlResult[])",
        "&nbsp;6 UpsertFindingsAsync(results)",
        "&nbsp;7 PostureScoreCalculator.Compute(results)",
        "&nbsp;8 audit.AppendAsync(AssessmentCompleted)",
        "<b>EvaluateControlAsync(control, ct)</b>",
        "&nbsp;&nbsp; level &gt; target &rarr; Skipped(out-of-scope reason)",
        "&nbsp;&nbsp; registry.For(action.ExecutorType).ExecuteAsync(&hellip;)",
        "&nbsp;&nbsp; AssertionEvaluator.Evaluate(json, rules, logic)",
        "<b>RunForControlAsync(tenantId, controlId)</b> &mdash; verification",
    ], sub="scan orchestration &mdash; knows no control", mono_lines=True, line_size=9),
        col(0), AY, span(1), AH, D.box(D.APP), parent=L["app"])

    page.node("svc_remed", D.card("RemediationService : IRemediationService", [
        "<b>PlanAsync(findingId, ct) &rarr; RemediationTask</b>",
        "<b>DryRunAsync(taskId, ct) &rarr; RemediationExecution</b>",
        "<b>RequestApprovalAsync(taskId, ct) &rarr; ApprovalRequest</b>",
        "<b>ExecuteAsync(taskId, ct)</b>",
        "&nbsp;1 licence gate &mdash; RequiredLicence &notin; tenant SKUs &rarr; refuse",
        "&nbsp;2 approval gate &mdash; request.Status == Approved",
        "&nbsp;3 SnapshotService.CaptureAsync(task)",
        "&nbsp;4 executor.ExecuteAsync(remediate payload)",
        "&nbsp;5 AssessmentService.RunForControlAsync(control)",
        "&nbsp;6 Pass &rarr; Finding.Status = Verified",
        "<b>RollbackAsync(taskId, ct)</b>",
        "&nbsp;1 SnapshotService.VerifyAsync(hash) &mdash; refuse on drift",
        "&nbsp;2 executor.ExecuteAsync(rollback payload)",
        "&nbsp;3 re-verify &rarr; Finding back to Open",
    ], sub="the only path that writes to a tenant", mono_lines=True, line_size=9),
        col(1), AY, span(1), AH, D.box(D.APP), parent=L["app"])

    page.node("agent", D.card("AiRemediationAgent : IRemediationAgent", [
        "<b>AdviseAsync(finding, ct) &rarr; Advisory</b>&nbsp;&nbsp;<i>// Tier 2+</i>",
        "<b>PlanAsync(finding, ct) &rarr; RemediationPlan</b>&nbsp;&nbsp;<i>// Tier 3</i>",
        "BuildContext(control, result, mappings, tenant licences)",
        "IAiClient.CompleteAsync(prompt, schema, ct)&nbsp;&nbsp;<i>// in-house AI</i>",
        "ValidatePlan(plan, control) &mdash; the rendered command must match",
        "&nbsp;&nbsp; the catalog payload with only its declared {{tokens}} filled",
        "RenderScript(action.Payload, action.Parameters)",
        "DeriveImpactTier(severity, userImpact, destructive)",
        "RequiresApproval / RequiredSignatures(plan, AgentPolicyOptions)",
        "<i>The AI proposes and explains. It never executes, never holds a",
        "credential, and cannot widen a payload beyond the catalog shape.",
        "Prompt, response and model version are stored with the task.</i>",
    ], sub="in-house AI, gates unchanged", mono_lines=True, line_size=9),
        col(2), AY, span(1), AH, D.box(D.APP), parent=L["app"])

    page.node("blast", D.card("BlastRadiusAnalyzer", [
        "<b>Analyze(auditEvidenceJson, parameters) &rarr; BlastRadius</b>",
        "reads reserved parameters:",
        "&nbsp;&nbsp; impactScope = tenant|users|resources|policies",
        "&nbsp;&nbsp; impactPath &mdash; JSON path to the affected objects",
        "&nbsp;&nbsp; impactNamePath / impactValuePath",
        "&nbsp;&nbsp; impactObjectType, proposedValue",
        "&nbsp;&nbsp; reversible, estimatedSeconds",
        "counters &rarr; { TenantWide, Users, Resources, Policies }",
        "ImpactedObjects[] { Name, CurrentValue, ProposedValue }",
        "&gt; LargeBlastRadiusThreshold (250) &rarr; +1 approver",
    ], sub="preview an approver can read", mono_lines=True, line_size=9),
        col(3), AY, span(1), AH, D.box(D.APP), parent=L["app"])

    page.node("appr_svc", D.card("ApprovalService", [
        "<b>RequestAsync(task, requiredSignatures) &rarr; ApprovalRequest</b>",
        "<b>RecordDecisionAsync(requestId, decision,</b>",
        "<b>&nbsp;&nbsp; approverId, comment)</b>",
        "distinct-approver check:",
        "&nbsp;&nbsp; approverId &notin; request.Signatures.ApproverId",
        "IsSatisfied(request) &rarr;",
        "&nbsp;&nbsp; Signatures.Count(Approved) &ge; RequiredSignatures",
        "ExpireStaleAsync(ttl) &rarr; Status = Expired",
        "every decision is an audit entry with the signer identity",
    ], sub="human-in-the-loop", mono_lines=True, line_size=9),
        col(4), AY, span(1), AH, D.box(D.APP), parent=L["app"])

    page.node("gates", D.card("Safety gate chain &mdash; evaluated before a single write reaches the tenant", [
        "<b>1 First remediation on a tenant</b> &rarr; always stops at the human gate,",
        "&nbsp;&nbsp;&nbsp; whatever the severity &nbsp;<i>AgentPolicyOptions.RequireApprovalOnFirstRemediation</i>",
        "<b>2 Severity &ge; ApprovalThreshold (Medium)</b> &rarr; one signature required",
        "<b>3 Impact tier Critical or destructive action</b> &rarr; two <u>distinct</u> approvers",
        "&nbsp;&nbsp;&nbsp; <i>AgentPolicyOptions.MultiSignatureThreshold</i>",
        "<b>4 Blast radius &gt; 250 impacted objects</b> &rarr; a second approver is added",
        "&nbsp;&nbsp;&nbsp; automatically &nbsp;<i>AgentPolicyOptions.LargeBlastRadiusThreshold</i>",
        "<b>5 Licence gate</b> &rarr; a control needing an SKU the tenant lacks can never",
        "&nbsp;&nbsp;&nbsp; execute, approved or not &nbsp;<i>RemediationService.ExecuteAsync</i>",
        "<b>6 Dry run</b> &rarr; <span style='font-family:Courier New'>-WhatIf</span> variant where published, otherwise the payload is",
        "&nbsp;&nbsp;&nbsp; rendered, never guessed &nbsp;<i>PowerShellExecutor, HttpApiExecutor</i>",
        "<b>7 Snapshot integrity</b> &rarr; rollback refuses a state whose SHA-256 no longer",
        "&nbsp;&nbsp;&nbsp; matches &nbsp;<i>RemediationService.RollbackAsync</i>",
        "<b>8 Timeout</b> &rarr; every payload runs in a child process with a hard kill",
        "<b>9 Maintenance window</b> &rarr; batch waves execute only inside the tenant window",
        "<b>10 Per-task isolation</b> &rarr; one failed task never aborts the rest of the wave",
        "<hr size='1'/><i>Gates 1&ndash;4 decide who has to sign. Gates 5&ndash;10 decide whether the",
        "write is allowed to happen at all &mdash; and they cannot be signed away.</i>",
    ], sub="zero unplanned downtime is a set of gates, not a promise", line_size=10),
        col(5), AY, span(2), 474, D.box(D.GATE), parent=L["app"])

    page.node("impact", D.card("Impact tier is derived, not declared", [
        "tier = max( SeverityTier(control.Severity),",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; UserImpactTier(control.UserImpact) )",
        "control.UserImpact != \"No Impact\" &rarr; at least Medium",
        "action.Parameters[\"destructive\"] == \"true\" &rarr; forced Critical",
        "action.Parameters[\"reversible\"] == \"false\" &rarr; approver warned",
        "&nbsp;&nbsp;&nbsp; up front; the control is marked non-reversible in the preview",
        "&nbsp;&nbsp;&nbsp; instead of failing at rollback time",
        "<hr size='1'/>tier drives &rarr; signature count &bull; dry-run requirement",
        "&nbsp;&nbsp;&nbsp; &bull; maintenance-window requirement &bull; roadmap ordering",
        "SeverityFactor: Low 1 &bull; Medium 2 &bull; High 3 &bull; Critical 4",
    ], sub="AgOneSafe.Application / policy", mono_lines=True, line_size=9),
        col(7), AY, span(2), AH, D.box(D.APP), parent=L["app"])

    page.node("snap_svc", D.card("SnapshotService", [
        "<b>CaptureAsync(task, ct) &rarr; ConfigurationSnapshot</b>",
        "runs the control's Snapshot action, or its Audit action,",
        "immediately before the write &mdash; never a cached read",
        "Payload = flat JSON of the settings the fix will change",
        "Sha256 = SHA256(canonical(Payload))",
        "<b>VerifyAsync(snapshot, ct)</b> &rarr; live state still hashes the same?",
        "<b>ResolveTokens(rollbackPayload, snapshot)</b>",
        "&nbsp;&nbsp; {{AuditDisabled}} &rarr; the captured value",
    ], sub="the rollback contract", mono_lines=True, line_size=9),
        col(1), AY2, span(1), AH2, D.box(D.APP), parent=L["app"])

    page.node("param", D.card("ParameterRenderer + PayloadSanitizer", [
        "<b>Render(payload, IDictionary&lt;string,string&gt;)</b>",
        "&nbsp;&nbsp; {{name}} substitution before <u>both</u> preview and execution,",
        "&nbsp;&nbsp; so the script an approver reads is byte-for-byte the",
        "&nbsp;&nbsp; script the agent runs",
        "<b>SanitizeForPowerShell(value)</b> &mdash; allow-list; drops",
        "&nbsp;&nbsp; ; &nbsp;| &nbsp;&amp; &nbsp;` &nbsp;newline &rarr; a tampered catalog row",
        "&nbsp;&nbsp; cannot chain a second statement",
        "<b>SanitizeForJson(value)</b> / <b>SanitizeForUri(value)</b>",
    ], sub="token substitution is the injection boundary", mono_lines=True, line_size=9),
        col(2), AY2, span(1), AH2, D.box(D.APP), parent=L["app"])

    page.node("lic", D.card("LicenceGate + ServiceEscalationService", [
        "<b>LicenceGate.Evaluate(control.RequiredLicence, tenant.Skus)</b>",
        "&nbsp;&nbsp; missing SKU &rarr; ExecutionRefused(reason) &mdash; even when approved",
        "<b>ServiceEscalationService.RaiseAsync(finding, reason)</b>",
        "&nbsp;&nbsp; &rarr; ServiceEscalation { Kind = Licence | Service }",
        "&nbsp;&nbsp; &rarr; Pax8McpClient.CreateQuoteAsync(sku, seats)",
        "the gap stays visible in the roadmap as a commercial action",
        "instead of a failed technical task",
    ], sub="a licence gap is a finding, not an error", mono_lines=True, line_size=9),
        col(3), AY2, span(1), AH2, D.box(D.APP), parent=L["app"])

    page.node("policy", D.card("AgentPolicyOptions", [
        "RequireApprovalOnFirstRemediation = true",
        "ApprovalThreshold = Medium",
        "MultiSignatureThreshold = Critical",
        "LargeBlastRadiusThreshold = 250",
        "DryRunRequiredBeforeExecute = true",
        "RequesterMayNotApprove = true&nbsp;&nbsp;<i>// separation of duties</i>",
        "AgenticRequiresTier = Tier3",
        "AdvisoryRequiresTier = Tier2",
        "MaxConcurrentRemediations = 4",
        "DefaultActionTimeoutSeconds = 120",
        "<i>configuration, bound from appsettings &mdash; the gate",
        "thresholds are policy, not code</i>",
    ], sub="IOptions&lt;AgentPolicyOptions&gt;", mono_lines=True, line_size=9),
        col(4), AY2, span(1), AH2, D.box(D.INFRA), parent=L["app"])

    page.node("states", D.card("Lifecycle state machines", [
        "<b>Assessment</b> Queued &rarr; Running &rarr; Completed | Failed",
        "<b>ControlResult</b> immutable evidence &mdash; written once, never updated",
        "<b>Finding</b> Open &rarr; Approved &rarr; Remediated &rarr; Verified",
        "&nbsp;&nbsp; a control that starts passing closes its finding as Verified;",
        "&nbsp;&nbsp; a regression <u>reopens the same finding</u>, never a duplicate",
        "<b>RemediationTask</b> Planned &rarr; DryRun &rarr; PendingApproval &rarr;",
        "&nbsp;&nbsp; Approved &rarr; Executing &rarr; Executed &rarr; Verified",
        "&nbsp;&nbsp; &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; &searr; Failed &rarr; RolledBack",
        "<b>ApprovalRequest</b> Pending &rarr; Approved | Rejected | Expired",
        "<i>Findings outlive assessments &mdash; that is what makes the audit",
        "trail survive a re-scan.</i>",
    ], sub="why findings outlive assessments", mono_lines=True, line_size=9),
        col(7), AY2, span(2), AH2, D.box(D.APP), parent=L["app"])

    # ----------------------------------------------------------------- eval
    EY, EH = 42, 205
    page.node("ev_eval", D.card("AssertionEvaluator", [
        "<b>Evaluate(json, IReadOnlyList&lt;AssertionRule&gt;, AssertionLogic)</b>",
        "&nbsp;&nbsp; &rarr; AssertionOutcome { Outcome, Reason, RequiredAction }",
        "AssertionLogic = All (default) | Any",
        "per rule: JsonPathResolver.Resolve(path)",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; &rarr; OperatorRegistry[rule.Operator]",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; &rarr; FailureMessageFormatter.Format(&hellip;)",
        "<b>a missing path fails every value comparison</b> &mdash; silently",
        "passing because the tenant did not return the property is",
        "the worst possible failure mode for a compliance tool",
        "no rules configured &rarr; Outcome.Manual (never Pass)",
    ], sub="raw JSON &rarr; verdict + written reason", mono_lines=True, line_size=9),
        col(1), EY, span(1), EH, D.box(D.EVAL), parent=L["eval"])

    page.node("ev_path", D.card("JsonPathResolver", [
        "<b>Resolve(JsonNode root, string path)</b>",
        "<i>(empty)</i> &rarr; document root",
        "AuditDisabled &rarr; property, case-insensitive",
        "defaultUserRolePermissions.allowedToCreateApps",
        "value[0].state &rarr; index then property",
        "value[*].properties.httpsOnly &rarr; projection",
        "[*].AuditEnabled &rarr; projection over a root array",
        "a single object PowerShell rendered as a 1-item array",
        "is unwrapped transparently",
    ], sub="deliberately smaller than JSONPath", mono_lines=True, line_size=9),
        col(2), EY, span(1), EH, D.box(D.EVAL), parent=L["eval"])

    page.node("ev_ops", D.card("OperatorRegistry &mdash; AssertionRule.Operator", [
        "Equals / NotEquals &mdash; every element for a projection;",
        "&nbsp;&nbsp; booleans and numbers normalised first",
        "AllEqual / AnyEqual &mdash; every / at least one projected value",
        "IsTrue / IsFalse &mdash; bool, or a string or number that coerces",
        "Contains / NotContains &mdash; substring or array membership",
        "GreaterThan / GreaterThanOrEqual / LessThan / LessThanOrEqual",
        "Between &mdash; numeric, inclusive, expected &hellip; secondary",
        "IsEmpty / IsNotEmpty &mdash; null, \"\", [], {}",
        "Regex &mdash; .NET regex with a 2-second timeout",
        "CountEquals / CountGreaterThanOrEqual /",
        "&nbsp;&nbsp; CountLessThanOrEqual / CountBetween &mdash; array length",
        "Exists / NotExists &mdash; does the path resolve at all",
    ], sub="add an operator here rather than C# per control", mono_lines=True, line_size=9),
        col(3), EY, span(2), EH, D.box(D.EVAL), parent=L["eval"])

    page.node("ev_msg", D.card("FailureMessageFormatter", [
        "<b>Format(template, actual, expected, secondary,</b>",
        "<b>&nbsp;&nbsp; path, count)</b>",
        "placeholders {actual} {expected} {secondary}",
        "&nbsp;&nbsp; {path} {count}",
        "rule.FailureMessage &rarr; ControlResult.Reason",
        "rule.Hint &rarr; ControlResult.RequiredAction",
        "<i>\"Organisation-wide mailbox auditing is disabled",
        "(AuditDisabled is true); no mailbox activity is being",
        "recorded.\"</i> &mdash; a CISO reads this without the evidence",
    ], sub="the gap-analysis wording", mono_lines=True, line_size=9),
        col(5), EY, span(1), EH, D.box(D.EVAL), parent=L["eval"])

    page.node("ev_score", D.card("PostureScoreCalculator", [
        "weight(c) = RiskWeight(1&ndash;10) &times; SeverityFactor(1&ndash;4)",
        "posture = 100 &times; &Sigma; weight(Pass)",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; &divide; &Sigma; weight(Pass + Fail)",
        "Error / Manual / Skipped are excluded from <u>both</u> sides",
        "and reported separately &mdash; an unreachable control is not",
        "evidence of a failure, and must not be counted as a pass",
        "<b>Compute(results) &rarr; PostureScore</b>",
        "<b>ByDomain(results)</b> / <b>ByNistFunction(results)</b>",
        "target maturity: a control above the tenant's level is",
        "Skipped with a reason, so L1&rarr;L2 moves the score for a",
        "defensible reason",
    ], sub="severity-weighted, not a control count", mono_lines=True, line_size=9),
        col(6), EY, span(1), EH, D.box(D.EVAL), parent=L["eval"])

    page.node("ev_audit", D.card("AuditLogService", [
        "<b>AppendAsync(AuditLogEntry entry, ct)</b>",
        "&nbsp;&nbsp; entry.PreviousHash = tail.Hash",
        "&nbsp;&nbsp; entry.Hash = SHA256(PreviousHash + canonical(entry))",
        "&nbsp;&nbsp; append-only: no update or delete path exists",
        "<b>VerifyChainAsync()</b> &rarr; first broken link (Sequence, Id)",
        "events: TenantOnboarded &bull; AssessmentStarted &bull;",
        "AssessmentCompleted &bull; FindingOpened / Reopened &bull;",
        "PlanCreated &bull; DryRunCompleted &bull; ApprovalRequested &bull;",
        "ApprovalSigned &bull; RemediationExecuted &bull; RollbackExecuted &bull;",
        "CatalogLoaded &bull; WorkbookImported &bull; MirrorFailed",
    ], sub="evidence is a by-product of the work", mono_lines=True, line_size=9),
        col(7), EY, span(1), EH, D.box(D.EVAL), parent=L["eval"])

    page.node("ev_outcome", D.card("ControlResult.Outcome &rarr; effect on score", [
        "<b>Pass</b> &mdash; assertions satisfied &rarr; numerator + denominator",
        "<b>Fail</b> &mdash; at least one assertion failed &rarr; denominator only;",
        "&nbsp;&nbsp;&nbsp; raises or refreshes a Finding",
        "<b>Error</b> &mdash; executor failed, or output was not JSON &rarr;",
        "&nbsp;&nbsp;&nbsp; excluded, reported separately",
        "<b>Manual</b> &mdash; ManualExecutor or no assertions &rarr; excluded,",
        "&nbsp;&nbsp;&nbsp; stays in the roadmap as human work",
        "<b>Skipped</b> &mdash; Level above the tenant target &rarr; excluded,",
        "&nbsp;&nbsp;&nbsp; with an explicit out-of-scope reason",
        "every outcome also carries Reason + RequiredAction +",
        "the exact command that ran (Transcript)",
    ], sub="five outcomes, no silent passes", line_size=9),
        col(8), EY, span(1), EH, D.box(D.EVAL), parent=L["eval"])

    # ---------------------------------------------------------------- infra
    IY, IH = 42, 215
    page.node("db", D.card("AgOneSafeDbContext : IAgOneSafeDbContext", [
        "DbSet&lt;ControlDefinition&gt; / &lt;ControlAction&gt; / &lt;AssertionRule&gt;",
        "DbSet&lt;TenantConnection&gt; / &lt;ConnectorHealthCheck&gt;",
        "DbSet&lt;Assessment&gt; / &lt;ControlResult&gt; / &lt;Finding&gt;",
        "DbSet&lt;RemediationTask&gt; / &lt;RemediationExecution&gt; / &lt;RemediationBatch&gt;",
        "DbSet&lt;ApprovalRequest&gt; / &lt;ApprovalSignature&gt;",
        "DbSet&lt;ConfigurationSnapshot&gt; / &lt;ServiceEscalation&gt;",
        "DbSet&lt;AuditLogEntry&gt;",
        "SaveChangesAsync(ct)",
        "<i>the interface lives in Application, the implementation here &mdash;",
        "that is what keeps orchestration testable without a server</i>",
        "UseSqlite (default) &rarr; UseSqlServer is a one-line switch;",
        "queries order by the monotonic key because SQLite cannot",
        "sort DateTimeOffset",
    ], sub="EF Core 8", mono_lines=True, line_size=9),
        col(1), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("cat_loader", D.card("ControlLibraryLoader", [
        "<b>LoadPacksAsync(App_Data/catalog/*.json, ct)</b>",
        "&nbsp;&nbsp; 117 CIS-aligned controls, shared by every tenant",
        "&nbsp;&nbsp; upsert on (Framework, ControlReference) &mdash; idempotent,",
        "&nbsp;&nbsp; safe to re-run after a revision, preserves history",
        "&nbsp;&nbsp; sets Category, ExecutionType and MinimumTier per control",
        "&nbsp;&nbsp; UpsertFrameworkMappingsAsync &mdash; CIS + NIST, many-to-many",
        "UpsertActionsAsync(control) &mdash; Audit / Remediate /",
        "&nbsp;&nbsp; Rollback / Snapshot",
        "UpsertAssertionsAsync(action)",
        "EmulatorSeedMerger.Merge(control.emulatorState)",
        "&nbsp;&nbsp; &rarr; deep-merge into emulator/tenant-seed.json so two",
        "&nbsp;&nbsp; controls can read the same cmdlet",
        "&rarr; CatalogLoadReport { Inserted, Updated, Errors }",
    ], sub="a catalogue change is a reviewable PR", mono_lines=True, line_size=9),
        col(2), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("importer", D.card("WorkbookImporter", [
        "<b>ImportAsync(Stream xlsx, benchmark, ct) &rarr; ImportReport</b>",
        "headers matched by name &rarr; column order does not matter",
        "Vendor Reference &bull; Level &bull; Title &bull; Audit by &bull;",
        "Remediation &bull; User impact &bull; CIS Control &bull; NIST CSF",
        "&#10003; stores Audit by / Remediation <u>verbatim</u>",
        "&#10003; promotes a cell holding exactly one read-only pipeline",
        "&nbsp;&nbsp;&nbsp; into a runnable Audit action; rewrites a trailing",
        "&nbsp;&nbsp;&nbsp; \"| fl\" into \"| Select-Object\" and appends ConvertTo-Json",
        "&#10007; never invents assertion rules &mdash; those controls land as",
        "&nbsp;&nbsp;&nbsp; manual work in the roadmap, listed in the report",
        "&#10007; never imports remediation as executable",
    ], sub="inventory in one pass, verdicts stay engineered", mono_lines=True, line_size=9),
        col(3), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("probe", D.card("ConnectorHealthProbe", [
        "<b>ProbeAsync(tenant, workload, ct) &rarr; ConnectorHealthCheck</b>",
        "reachability + admin-consent probe per workload:",
        "&nbsp;&nbsp; Graph &bull; ExchangeOnline &bull; Teams &bull; SharePoint &bull; ARM",
        "calls IControlExecutor.IsAvailableAsync(ct)",
        "records { Workload, Healthy, Detail, CheckedAt }",
        "surfaced on the tenant page and re-run on demand",
        "least privilege: the onboarding consent list is built from",
        "the RequiredScopes of the actions on <u>enabled</u> controls, so",
        "disabling a benchmark section shrinks the permission ask",
    ], sub="per-workload health", mono_lines=True, line_size=9),
        col(4), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("kv_prov", D.card("KeyVaultSecretProvider", [
        "<b>GetSecretAsync(secretUri, ct) &rarr; string</b>",
        "the product database stores only the secret's URI &mdash;",
        "never the value",
        "the value is injected into the executor child process at",
        "run time and never lands in a generated script file",
        "scoped cache; excluded from logging and from the",
        "transcript written to the audit trail",
    ], sub="Azure Key Vault client", mono_lines=True, line_size=9),
        col(5), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("tok_prov", D.card("ClientCredentialsTokenProvider : ITokenProvider", [
        "<b>GetTokenAsync(tenantId, resource, scopes, ct)</b>",
        "one multi-tenant app registration per platform deployment;",
        "admin consent per customer tenant",
        "token cache keyed by (tenantId, resource)",
        "<b>MVP: throws a clear NotConfigured error rather than",
        "pretending</b> &mdash; registering an Azure.Identity-backed provider",
        "is the switch into Live mode",
    ], sub="app-only auth", mono_lines=True, line_size=9),
        col(6), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("purview_mirror", D.card("PurviewAuditMirror", [
        "<b>MirrorAsync(AuditLogEntry, ct)</b>",
        "production mirrors every audit record into the customer's",
        "own immutable log, so the evidence survives the platform",
        "a failed mirror is itself an audit event (MirrorFailed)",
        "the local chain stays authoritative for VerifyChainAsync",
    ], sub="customer-side immutability", mono_lines=True, line_size=9),
        col(7), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    page.node("pax_client", D.card("AiClient : IAiClient", [
        "<b>CompleteAsync(prompt, responseSchema, ct)</b>",
        "the in-house AI service &mdash; advisory text and agentic plans",
        "response is schema-validated and rejected if it does not fit,",
        "so the model cannot introduce a free-form command",
        "prompt, response, model version and latency stored with the task",
        "no secrets, tokens or personal data are included in a prompt",
        "<i>Pax8McpClient sits beside it for licence escalations</i>",
    ], sub="internal AI service client", mono_lines=True, line_size=9),
        col(8), IY, span(1), IH, D.box(D.INFRA), parent=L["infra"])

    # ----------------------------------------------------------------- data
    DY, DH = 36, 160
    page.node("sql_cat", D.card("SAFE DB &mdash; control library", [
        "ControlDefinitions&nbsp;&nbsp;<i>117, shared</i>",
        "ControlCategories &bull; ControlActions",
        "AssertionRules &bull; FrameworkMappings",
        "Tiers &bull; ControlTierAvailability",
        "<i>a control is a row, not code</i>",
    ], sub="one database, all tiers", mono_lines=True, line_size=10),
        col(1), DY, span(1), DH, D.store(), parent=L["data"])

    page.node("sql_ops", D.card("SQL &mdash; tenants &amp; evidence", [
        "TenantConnections",
        "ConnectorHealthChecks",
        "Assessments",
        "ControlResults <i>(immutable)</i>",
        "Findings <i>(outlive assessments)</i>",
    ], sub="scan output", mono_lines=True, line_size=10),
        col(2), DY, span(1), DH, D.store(), parent=L["data"])

    page.node("sql_remed", D.card("SQL &mdash; remediation &amp; approvals", [
        "RemediationTasks / RemediationExecutions",
        "RemediationBatches",
        "ApprovalRequests / ApprovalSignatures",
        "ConfigurationSnapshots <i>(+ Sha256)</i>",
        "ServiceEscalations",
    ], sub="the write path's paper trail", mono_lines=True, line_size=10),
        col(3), DY, span(1), DH, D.store(), parent=L["data"])

    page.node("sql_audit", D.card("SQL &mdash; audit chain", [
        "AuditLogEntries",
        "&nbsp;&nbsp; Sequence, Actor, Action,",
        "&nbsp;&nbsp; Payload, PreviousHash, Hash",
        "append-only, SHA-256 chained",
    ], sub="hash-chained", mono_lines=True, line_size=10),
        col(4), DY, span(1), DH, D.store(), parent=L["data"])

    page.node("kv_store", D.card("Azure Key Vault", [
        "per-tenant client secret",
        "or certificate",
        "product DB holds the URI only",
    ], sub="secret store", mono_lines=True, line_size=10),
        col(5), DY, span(1), DH, D.store(), parent=L["data"])

    page.node("packs", D.card("App_Data/catalog/*.json", [
        "one JSON pack per benchmark section",
        "{ benchmark, version, controls[] }",
        "control &rarr; audit / remediation /",
        "&nbsp;&nbsp; rollback / emulatorState",
        "MVP ships 59 curated controls",
    ], sub="authoring format", mono_lines=True, line_size=10),
        col(6), DY, span(1), DH, D.document(), parent=L["data"])

    page.node("seed", D.card("App_Data/emulator/tenant-seed.json", [
        "deterministic per-tenant state doc",
        "keyed by cmdlet / graph path",
        "deep-merged from every control's",
        "&nbsp;&nbsp; emulatorState block",
        "genuinely mutated by write verbs",
    ], sub="Simulation-mode fixture", mono_lines=True, line_size=10),
        col(7), DY, span(1), DH, D.document(), parent=L["data"])

    page.node("workbook", D.card("Customer CIS workbook (.xlsx)", [
        "Vendor Reference / Level / Title /",
        "Audit by / Remediation /",
        "User impact / CIS Control / NIST CSF",
        "the full inventory behind the MVP",
        "&nbsp;&nbsp; catalog",
    ], sub="import source", mono_lines=True, line_size=10),
        col(8), DY, span(1), DH, D.document(), parent=L["data"])

    # ----------------------------------------------------------------- exec
    XY, XH = 42, 215
    XY2, XH2 = 277, 100

    page.node("registry", D.card("IControlExecutor + ControlExecutorRegistry", [
        "<b>interface IControlExecutor</b>",
        "&nbsp;&nbsp; ExecutorType ExecutorType { get; }",
        "&nbsp;&nbsp; Task&lt;bool&gt; IsAvailableAsync(ct = default)",
        "&nbsp;&nbsp; Task&lt;ExecutionResult&gt; ExecuteAsync(ExecutionRequest)",
        "<b>ControlExecutorRegistry.For(ExecutorType)</b>",
        "&nbsp;&nbsp; resolved from IEnumerable&lt;IControlExecutor&gt; (DI)",
        "<i>Supporting a new runtime &mdash; Azure CLI, Kusto, an HTTP API on a",
        "partner product &mdash; is one class plus one DI registration. The scan",
        "engine, the remediation pipeline, the gates and the UI do not change.</i>",
    ], sub="the extension point", mono_lines=True, line_size=9),
        col(0), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("ps_exec", D.card("PowerShellExecutor", [
        "<b>ExecuteAsync(request)</b>",
        "&nbsp;1 Render(payload, sanitised parameters)",
        "&nbsp;2 write scratch .ps1 into a temp directory",
        "&nbsp;3 pwsh -NoProfile -NonInteractive -File &lt;script&gt;",
        "&nbsp;4 tenant secret injected as an <u>environment variable</u>",
        "&nbsp;&nbsp;&nbsp; on the child process, never into the script file",
        "&nbsp;5 Connect-* for request.Module (EXO / Teams / SPO)",
        "&nbsp;6 hard timeout &rarr; Kill(entireProcessTree: true)",
        "&nbsp;7 scan the transcript <u>backwards</u> for the trailing JSON",
        "&nbsp;8 finally: delete the scratch script",
        "DryRun &rarr; -WhatIf variant where published, otherwise the",
        "rendered payload is returned as a preview (never guessed)",
    ], sub="out-of-process by design", mono_lines=True, line_size=9),
        col(1), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("graph_exec", D.card("MicrosoftGraphExecutor", [
        "payload = request descriptor:",
        "{ method, path, emulatorKey, select, body }",
        "token = ITokenProvider.GetTokenAsync(tenant, graph)",
        "GET / HEAD are reads &mdash; anything else is a write and is",
        "&nbsp;&nbsp; refused during a dry run",
        "select unwraps e.g. \"value\" before assertions run",
        "/v1.0 and /beta; app-only client credentials",
    ], sub="ExecutorType.MicrosoftGraph", mono_lines=True, line_size=9),
        col(2), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("arm_exec", D.card("AzureRestExecutor", [
        "token for https://management.azure.com",
        "path appended to the executor base address",
        "api-version per resource type",
        "HTTP through the Azure Lighthouse delegation",
        "writes refused during a dry run, same rule as Graph",
    ], sub="ExecutorType.AzureRest", mono_lines=True, line_size=9),
        col(3), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("arg_exec", D.card("AzureResourceGraphExecutor", [
        "POST /providers/Microsoft.ResourceGraph/resources",
        "KQL query carried in the payload descriptor",
        "paging via $skipToken until the page is short",
        "returns a JSON collection the assertions project over,",
        "&nbsp;&nbsp; e.g. value[*].properties.httpsOnly",
    ], sub="ExecutorType.AzureResourceGraph", mono_lines=True, line_size=9),
        col(4), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("http_exec", D.card("McpExecutor", [
        "payload = { server, tool, arguments, emulatorKey }",
        "connects to the named MCP server, lists its tools once,",
        "then calls the named tool with its declared arguments",
        "an argument that is not in the tool schema is refused",
        "read-only tools allowed in a dry run; a state-changing",
        "tool call is refused until the task is approved",
        "<i>this is how a service with an MCP endpoint becomes a</i>",
        "<i>control without any new platform code</i>",
    ], sub="ControlType.Mcp", mono_lines=True, line_size=9),
        col(5), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("man_exec", D.card("ManualExecutor", [
        "payload = human instructions (verbatim CIS wording,",
        "&nbsp;&nbsp; including portal click-paths)",
        "returns Outcome.Manual",
        "keeps the control in the roadmap as human work",
        "<b>instead of silently passing it</b>",
    ], sub="ExecutorType.Manual", mono_lines=True, line_size=9),
        col(6), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("exec_dto", D.card("Execution contract", [
        "<b>record ExecutionRequest(</b>",
        "&nbsp;&nbsp; TenantConnection Tenant, ControlAction Action,",
        "&nbsp;&nbsp; string Payload, IDictionary&lt;string,string&gt; Parameters,",
        "&nbsp;&nbsp; ExecutionMode Mode, bool DryRun,",
        "&nbsp;&nbsp; int TimeoutSeconds, string? Module, string? RequiredScopes)",
        "<b>record ExecutionResult(</b>",
        "&nbsp;&nbsp; bool Success, string? Json, string Transcript,",
        "&nbsp;&nbsp; int DurationMs, int? ExitCode, string? Error)",
        "Json is what the assertions run against;",
        "Transcript is what the auditor reads.",
    ], sub="one shape for every runtime", mono_lines=True, line_size=9),
        col(7), XY, span(1), XH, D.box(D.EXEC), parent=L["exec"])

    page.node("iso_note", D.card("Why out of process", [
        "&#8226; a runaway or hostile payload cannot take the web",
        "&nbsp;&nbsp; application down with it",
        "&#8226; the process boundary is the natural place to enforce",
        "&nbsp;&nbsp; the timeout (hard kill of the whole tree)",
        "&#8226; the child process is where the tenant secret is injected,",
        "&nbsp;&nbsp; so it never lands in the generated script file",
    ], line_size=9), col(8), XY, span(1), XH, D.note(9), parent=L["exec"])

    page.node("ps_json_note", D.card("Trailing-JSON contract", [
        "emit JSON last; Write-Host diagnostics above it are fine",
        "use Select-Object, never Format-List / fl &mdash; Format-*",
        "emits formatting records that do not serialise",
    ], line_size=9), col(1), XY2, span(1), XH2, D.note(9), parent=L["exec"])

    page.node("emulator", D.card("AgTenantEmulator.psm1 &mdash; Simulation mode is not a stub layer", [
        "installs a <b>CommandNotFoundAction</b> handler, so any Verb-Noun PowerShell cannot resolve is served from tenant-seed.json:",
        "read verbs return the stored object &bull; write verbs merge their named parameters back into it &rarr; <b>the state is genuinely mutated</b>",
        "the real catalog payload runs unmodified in a real pwsh process: scan fails &rarr; fix changes state &rarr; verification re-scan passes &rarr; rollback restores",
    ], line_size=9), col(2), XY2, span(2), XH2, D.box(D.WARN, fontsize=10), parent=L["exec"])

    page.node("mode_note", D.card("ExecutionMode", [
        "TenantConnection.ExecutionMode = Live | Simulation",
        "every executor honours it; the same catalog",
        "payload runs either way &mdash; demonstrable in a sales",
        "conversation, testable in CI, safe to develop against",
    ], line_size=9), col(4), XY2, span(1), XH2, D.note(9), parent=L["exec"])

    page.node("dry_note", D.card("Dry-run rule", [
        "reads (GET / HEAD) are allowed;",
        "any write verb or non-read method is refused",
        "while ExecutionRequest.DryRun is true",
    ], line_size=9), col(5), XY2, span(1), XH2, D.note(9), parent=L["exec"])

    # ------------------------------------------------------------------ ext
    TY, TH = 36, 145
    page.node("exo_ext", D.card("Exchange Online / Teams / SharePoint", [
        "Connect-ExchangeOnline &bull; Connect-MicrosoftTeams",
        "Connect-SPOService / Connect-PnPOnline",
        "app-only, certificate or secret",
        "Exchange.ManageAsApp and friends",
    ], sub="PowerShell workloads", mono_lines=True, line_size=9),
        col(1), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("graph_ext", D.card("Microsoft Graph", [
        "/v1.0 and /beta",
        "policies, users, devices, CA policies,",
        "authorizationPolicy, auditLogs",
    ], sub="graph.microsoft.com", mono_lines=True, line_size=9),
        col(2), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("arm_ext", D.card("Azure Resource Manager", [
        "management.azure.com",
        "delegated through Azure Lighthouse with a",
        "purpose-built role covering only the resource",
        "types the Azure catalog touches",
    ], sub="customer subscriptions", mono_lines=True, line_size=9),
        col(3), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("arg_ext", D.card("Azure Resource Graph", [
        "tenant-wide KQL inventory",
        "the cheap way to assert across every",
        "storage account, NSG or key vault at once",
    ], sub="resource inventory", mono_lines=True, line_size=9),
        col(4), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("partner_ext", D.card("MCP servers", [
        "tool endpoints exposed by Microsoft and",
        "partner services, and by AG ONE itself",
        "tools are discovered, not hard-coded",
    ], sub="ControlType.Mcp target", mono_lines=True, line_size=9),
        col(5), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("entra_ext", D.card("Entra ID &mdash; token endpoint", [
        "/{tenantId}/oauth2/v2.0/token",
        "client credentials, admin consent per tenant",
        "consent list built from the RequiredScopes of",
        "enabled controls only",
    ], sub="login.microsoftonline.com", mono_lines=True, line_size=9),
        col(6), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("purview_ext", D.card("Microsoft Purview audit log", [
        "the customer's own immutable log",
        "receives a mirror of every audit entry",
        "compliance evidence survives the platform",
    ], sub="customer tenant", mono_lines=True, line_size=9),
        col(7), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    page.node("pax_ext", D.card("In-house AI service + Pax8", [
        "AI: advisory text and agentic plans, called",
        "server to server, never given a credential",
        "Pax8: licence escalations become quotes",
    ], sub="internal + commercial", mono_lines=True, line_size=9),
        col(8), TY, span(1), TH, D.box(D.EXT), parent=L["ext"])

    index = _edges(page, gap_y, top)
    _connector_key(page, index, y=lane_bounds["ext"][1] + 44)
    return page


def _connector_key(page: D.Page, index: list[tuple[str, str]], y: int) -> None:
    """Foot-of-page key, so the short connector labels are not a mystery."""
    def order_key(step: str) -> tuple[int, str]:
        digits = "".join(c for c in step if c.isdigit())
        return int(digits or 0), step[len(step[0]) + len(digits):]

    groups: dict[str, list[str]] = {"S": [], "R": [], "A": [], "C": [], "H": []}
    for step, description in sorted(index, key=lambda pair: order_key(pair[0])):
        groups[step[0]].append(f"<b>{step}</b>&nbsp; {description}")

    titles = {
        "S": ("Scan path", D.C_SCAN),
        "R": ("Remediation path", D.C_REMED),
        "A": ("Audit path", D.C_AUDIT),
        "C": ("Catalog / import path", D.C_CATALOG),
        "H": ("Health probe", D.C_SECRET),
    }
    order = ["S", "R", "A", "C", "H"]
    widths = {"S": 1060, "R": 1060, "A": 620, "C": 620, "H": 300}

    page.text("Connector key &mdash; connectors that only had a column gap to label carry the bare step id",
              40, y - 30, 1600, 24, D.subtitle(13))
    x = 40
    for key in order:
        lines = groups[key]
        if not lines:
            continue
        title_text, colour = titles[key]
        page.node(None, D.card(f"<font color='{colour}'>{title_text}</font>", lines, line_size=10),
                  x, y, widths[key], 0, D.box(D.NEUTRAL, fontsize=11))
        x += widths[key] + 20


def _port(exit_x=None, exit_y=None, entry_x=None, entry_y=None) -> str:
    """Style fragment pinning an edge to a specific side of its endpoints."""
    frag = ""
    if exit_x is not None:
        frag += f"exitX={exit_x};exitY={exit_y};exitDx=0;exitDy=0;"
    if entry_x is not None:
        frag += f"entryX={entry_x};entryY={entry_y};entryDx=0;entryDy=0;"
    return frag


def _edges(page: D.Page, gap_y, top) -> list[tuple[str, str]]:
    """Draw every connector and return the (id, description) index for the key.

    Connectors that run between two adjacent cards only have the 24 px column
    gap to put a label in, so those carry the bare step id and the wording lives
    in the index panel at the foot of the page.
    """
    index: list[tuple[str, str]] = []

    def L(step: str, description: str, short: bool = False) -> str:
        index.append((step, description))
        return step if short else f"{step} {description}"

    # gap bands between lanes; several connectors share a band at different y
    g_uw = gap_y("ui", "web")
    g_ww = gap_y("web", "worker")
    g_wa = gap_y("worker", "app")
    g_ae = gap_y("app", "eval")
    g_ei = gap_y("eval", "infra")
    g_id = gap_y("infra", "data")
    g_dx = gap_y("data", "exec")
    g_xt = gap_y("exec", "ext")

    # in-lane buses (free bands inside a lane, used for same-lane fan-out)
    app_top_bus = top("app") + 26
    app_row_bus = top("app") + 320
    eval_bus = top("eval") + 258
    exec_bus = top("exec") + 266

    def E(src, tgt, label, style, waypoints=(), offset=None):
        page.edge(src, tgt, label, style, waypoints=waypoints, label_offset=offset)

    scan = lambda extra="": D.edge(D.C_SCAN, extra=extra)
    scan_d = lambda extra="": D.edge(D.C_SCAN, dashed=True, extra=extra)
    remed = lambda extra="": D.edge(D.C_REMED, extra=extra)
    remed_d = lambda extra="": D.edge(D.C_REMED, dashed=True, extra=extra)
    cat = lambda extra="": D.edge(D.C_CATALOG, extra=extra)
    aud = lambda extra="": D.edge(D.C_AUDIT, extra=extra)
    ext = lambda extra="": D.edge(D.C_EXT, extra=extra)
    ext_d = lambda extra="": D.edge(D.C_EXT, dashed=True, extra=extra)
    sec = lambda extra="": D.edge(D.C_SECRET, dashed=True, extra=extra)
    uie = lambda extra="": D.edge(D.C_UI, dashed=True, extra=extra)
    fan = lambda extra="": D.edge("#9aa4ae", dashed=True, width=1.1, extra=extra)
    # ---------------------------------------------------------------- actors
    # the five request paths share one 34 px band between the lanes, so they are
    # staggered inside it and carry bare step ids
    E("a_eng", "c_assess", L("S1", "POST /Assessments/Run(tenantId, TargetLevel)", short=True),
      scan(_port(0.5, 1, 0.5, 0)), waypoints=[(397, g_uw - 12)])
    E("a_eng", "c_remed",
      L("R1", "POST /Remediation/Plan &bull; DryRun &bull; RequestApproval &bull; Execute &bull; Rollback", short=True),
      remed(_port(0.5, 1, 0.5, 0)), waypoints=[(397, g_uw - 6)])
    E("a_ciso", "c_appr", L("R9", "POST /Approvals/Decide(requestId, Approved, comment)", short=True),
      remed(_port(0.5, 1, 0.5, 0)), waypoints=[(167, g_uw)])
    E("a_aud", "c_audit", L("A1", "GET /Audit &bull; POST VerifyChain", short=True),
      aud(_port(0.5, 1, 0.5, 0)), waypoints=[(657, g_uw + 6)])
    E("a_eng", "c_cat", L("C1", "POST /Catalog/LoadPacks &bull; ImportWorkbook", short=True),
      cat(_port(0.5, 1, 0.5, 0)), waypoints=[(397, g_uw + 12)])
    E("c_assess", "browser", L("S2", "302 &rarr; the page polls GET Status(id)"), uie())

    # ------------------------------------------------------------ scan path
    E("c_assess", "q_scan", L("S3", "IScanQueue.Enqueue(ScanRequest)"), scan())
    E("q_scan", "w_scan", L("S4", "ReadAllAsync(ct)"), scan())
    E("w_scan", "svc_assess", L("S5", "IAssessmentService.RunAsync(req, ct)"), scan())

    E("svc_assess", "db",
      L("S6", "LoadControlsAsync &mdash; enabled controls + actions + assertion rules", short=True),
      scan(_port(0.25, 1, 0.15, 0)), waypoints=[(185, g_ei - 10)])
    E("db", "sql_cat", L("S7", "EF Core query", short=True), scan(_port(0.3, 1, 0.3, 0)))
    E("svc_assess", "registry",
      L("S8", "registry.For(action.ExecutorType).ExecuteAsync(ExecutionRequest)", short=True),
      scan(_port(0.75, 1, 0.75, 0)))

    for target in ("ps_exec", "graph_exec", "arm_exec", "arg_exec", "http_exec", "man_exec"):
        E("registry", target, "", fan(_port(0.5, 1, 0.5, 1)),
          waypoints=[(280, exec_bus)])

    E("ps_exec", "exo_ext", L("S9", "pwsh child process &mdash; Live", short=True), ext(_port(0.5, 1, 0.5, 0)))
    E("ps_exec", "emulator", L("S9a", "Simulation mode", short=True), ext_d(_port(1, 0.9, 0, 0.3)),
      waypoints=[(HW_A, top("exec") + 240)])
    E("seed", "emulator", L("S9b", "read state, merge write verbs back", short=True),
      ext_d(_port(0.5, 1, 0, 0.75)),
      waypoints=[(HW_A + 8, g_dx + 8), (HW_A + 8, top("exec") + 352)])
    E("graph_exec", "graph_ext", L("S10", "GET {path}", short=True), ext(_port(0.5, 1, 0.5, 0)))
    E("arm_exec", "arm_ext", L("S11", "ARM REST via Lighthouse", short=True), ext(_port(0.5, 1, 0.5, 0)))
    E("arg_exec", "arg_ext", L("S12", "POST KQL query", short=True), ext(_port(0.5, 1, 0.5, 0)))
    E("http_exec", "partner_ext", L("S13", "partner API call", short=True), ext(_port(0.5, 1, 0.5, 0)))

    E("graph_exec", "tok_prov", L("S14", "GetTokenAsync(tenantId, resource)", short=True),
      sec(_port(0.5, 0, 0.15, 1)),
      waypoints=[(1088, g_dx - 10), (HW_C, g_dx - 10), (HW_C, g_id + 10)])
    E("tok_prov", "entra_ext", L("S15", "client credentials + admin consent per tenant", short=True),
      sec(_port(0.05, 1, 0.05, 0)), waypoints=[(HW_C, g_id), (HW_C, g_xt)])
    E("kv_prov", "kv_store", L("S15a", "secret URI &rarr; value", short=True),
      sec(_port(0.5, 1, 0.5, 0)))
    E("kv_prov", "ps_exec",
      L("S15b", "secret injected as an env var on the child process", short=True),
      sec(_port(0.1, 1, 0.85, 0)), waypoints=[(HW_A - 8, g_id - 10), (HW_A - 8, g_dx - 10)])

    E("ps_exec", "svc_assess",
      L("S16", "ExecutionResult { Success, Json, Transcript, DurationMs, ExitCode }", short=True),
      scan(_port(0.15, 0, 0.9, 1)), waypoints=[(HW_A - 8, g_dx + 10), (HW_A - 8, g_ae + 10)])

    E("svc_assess", "ev_eval", L("S17", "Evaluate(json, rules, AssertionLogic)"),
      scan(_port(0.5, 1, 0.3, 0)))
    E("ev_eval", "ev_path", L("S18", "Resolve(root, rule.Path)", short=True),
      scan(_port(1, 0.35, 0, 0.35)))
    E("ev_eval", "ev_ops", L("S19", "apply rule.Operator", short=True),
      scan(_port(0.6, 1, 0.5, 1)), waypoints=[(760, eval_bus)])
    E("ev_eval", "ev_msg", L("S20", "Format(rule.FailureMessage) + rule.Hint", short=True),
      scan(_port(0.75, 1, 0.5, 1)), waypoints=[(790, eval_bus + 6)])
    E("ev_eval", "svc_assess", L("S21", "Outcome &bull; Reason &bull; RequiredAction"),
      scan_d(_port(0.1, 0, 0.62, 1)))
    E("svc_assess", "ev_score", L("S22", "Compute(results) &rarr; posture"),
      scan(_port(0.9, 1, 0.5, 0)), waypoints=[(432, g_ae - 10)])
    E("svc_assess", "db", L("S23", "PersistResultsAsync + UpsertFindingsAsync", short=True),
      scan(_port(0.5, 1, 0.5, 0)), waypoints=[(280, g_ei + 4)])
    E("db", "sql_ops", L("S24", "ControlResults (immutable) + Findings", short=True), scan(_port(0.7, 1, 0.3, 0)))

    # --------------------------------------------------------- audit path
    E("svc_assess", "ev_audit", L("A2", "AppendAsync(AssessmentStarted / AssessmentCompleted)"),
      aud(_port(0.97, 1, 0.5, 0)), waypoints=[(451, g_ae - 4)])
    E("ev_audit", "db", L("A3", "append-only insert", short=True), aud(_port(0.2, 1, 0.85, 0)),
      waypoints=[(2994, g_ei + 12)])
    E("db", "sql_audit", L("A4", "AuditLogEntries (PreviousHash, Hash)", short=True), aud(_port(0.9, 1, 0.5, 0)))
    E("ev_audit", "purview_mirror", L("A5", "MirrorAsync(entry)", short=True), aud(_port(0.6, 1, 0.6, 0)))
    E("purview_mirror", "purview_ext",
      L("A6", "mirror into the customer's immutable log", short=True),
      aud(_port(0.05, 1, 0.05, 0)), waypoints=[(HW_D, g_id), (HW_D, g_xt)])

    # --------------------------------------------------- remediation path
    E("c_remed", "svc_remed", L("R2", "PlanAsync(findingId, ct)"), remed(_port(0.5, 1, 0.5, 0)),
      waypoints=[(1492, g_wa)])
    E("c_appr", "appr_svc", L("R10", "RecordDecisionAsync(requestId, decision, approverId)"),
      remed(_port(0.5, 1, 0.5, 0)))
    E("svc_remed", "agent", L("R3", "IRemediationAgent.PlanAsync(finding, ct)", short=True),
      remed(_port(1, 0.3, 0, 0.3)))
    E("agent", "blast", L("R4", "Analyze(evidence, parameters)", short=True),
      remed(_port(1, 0.35, 0, 0.35)))
    E("agent", "policy", L("R5", "RequiresApproval / RequiredSignatures", short=True),
      remed(_port(0.5, 1, 0.5, 0)), waypoints=[(1896, app_row_bus)])
    E("policy", "gates", L("R6", "gate thresholds", short=True), remed(_port(1, 0.5, 0, 0.79)))
    E("blast", "gates", L("R7", "blast radius &gt; 250 &rarr; +1 approver", short=True),
      remed(_port(0.5, 1, 0, 0.55)), waypoints=[(1700, app_row_bus)])
    E("svc_remed", "param", L("R8", "Render(payload, parameters) + sanitise", short=True),
      remed(_port(0.6, 1, 0.5, 0)), waypoints=[(1088, app_row_bus)])
    E("appr_svc", "svc_remed", L("R11", "IsSatisfied(request) &rarr; execution unlocked", short=True),
      remed_d(_port(0.5, 0, 0.25, 0)), waypoints=[(1896, app_top_bus), (589, app_top_bus)])
    E("svc_remed", "snap_svc", L("R12", "CaptureAsync(task) &rarr; SHA-256 snapshot", short=True),
      remed(_port(0.25, 1, 0.25, 0)))
    E("snap_svc", "db", L("R13", "ConfigurationSnapshot { Payload, Sha256 }", short=True),
      remed(_port(0.95, 1, 0.95, 0)), waypoints=[(HW_A + 8, g_ae - 4), (HW_A + 8, g_ei - 4)])
    E("svc_remed", "registry",
      L("R14", "ExecuteAsync &mdash; DryRun &rarr; Snapshot &rarr; Remediate &rarr; Rollback", short=True),
      remed(_port(0.05, 1, 0.3, 0)),
      waypoints=[(513, top("app") + 320), (200, top("app") + 320)])
    E("svc_remed", "svc_assess",
      L("R15", "RunForControlAsync(control) &mdash; verification re-scan", short=True),
      remed(_port(0, 0.72, 1, 0.72)))
    E("w_win", "svc_remed", L("R16", "ExecuteAsync(taskId) inside the maintenance window"),
      remed(_port(0.35, 1, 0.75, 0)))
    E("db", "sql_remed", L("R17", "tasks, executions, approvals, snapshots, escalations", short=True),
      remed(_port(0.55, 1, 0.4, 0)))
    E("pax_client", "pax_ext", L("R18", "CreateQuoteAsync(sku, seats)", short=True),
      remed(_port(0.1, 1, 0.1, 0)), waypoints=[(HW_E, g_id), (HW_E, g_xt)])

    # ------------------------------------------------------- catalog path
    E("c_cat", "cat_loader", L("C2", "LoadPacksAsync(App_Data/catalog/*.json)", short=True),
      cat(_port(0.5, 1, 0.5, 0)), waypoints=[(2704, g_ww), (HW_D, g_ww), (HW_D, g_ei - 18)])
    E("packs", "cat_loader", L("C3", "read the packs", short=True), cat(_port(0.3, 0, 0.85, 1)))
    E("cat_loader", "db", L("C4", "upsert on (Benchmark, VendorReference)", short=True),
      cat(_port(0, 0.5, 1, 0.5)))
    E("cat_loader", "seed", L("C5", "EmulatorSeedMerger.Merge(emulatorState)", short=True),
      cat(_port(0.7, 1, 0.5, 0)), waypoints=[(1200, g_id - 12), (3108, g_id - 12)])
    E("c_cat", "importer", L("C6", "ImportWorkbook(IFormFile)", short=True),
      cat(_port(0.4, 1, 0.5, 0)), waypoints=[(2650, g_ww - 12), (HW_D - 14, g_ww - 12),
                                             (HW_D - 14, g_ei - 26), (1492, g_ei - 26)])
    E("workbook", "importer", L("C7", "read the .xlsx", short=True), cat(_port(0.5, 0, 0.15, 1)),
      waypoints=[(3400, g_id - 24), (1350, g_id - 24)])
    E("importer", "sql_cat",
      L("C8", "upsert inventory + NIST mapping; assertions stay an engineering step", short=True),
      cat(_port(0.5, 1, 0.8, 0)), waypoints=[(1492, g_id + 12), (720, g_id + 12)])

    # ------------------------------------------------------------- health
    E("probe", "registry", L("H1", "IsAvailableAsync(ct) per workload", short=True),
      sec(_port(0.1, 1, 0.15, 0)), waypoints=[(150, g_id - 12)])

    return index
