"""Page 5 - project / type map with method signatures and dependency direction."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("Type map + method signatures", width=3400, height=2260)

    page.text("Project and type map &mdash; the dependency direction is inward",
              40, 18, 1700, 32, D.title(23))
    page.text(
        "<b>Application</b> declares <b>IAgOneSafeDbContext</b> and <b>IControlExecutor</b>; <b>Infrastructure</b> implements them. "
        "That is what keeps the orchestration testable without a database server or a customer tenant &mdash; engine tests run "
        "against SQLite in memory, and the PowerShell tests spawn a real <b>pwsh</b>.",
        40, 52, 2200, 44, D.subtitle(12))

    dep = D.edge("#3a4149", width=2.0, extra="dashed=1;dashPattern=8 4;")
    impl = D.edge("#82b366", width=1.8,
                  extra="endArrow=block;endFill=0;endSize=12;dashed=1;dashPattern=8 4;")

    def project(ident, label, x, y, w, h, stroke):
        return page.node(ident, label, x, y, w, h, D.group("#ffffff", stroke, 13))

    # each column is a stack, so a card that needs an extra line pushes the rest
    # down instead of overlapping it; the group is resized to fit afterwards
    stacks = {}

    # ---------------------------------------------------------------- domain
    dom = project("pr_domain", "AgOneSafe.Domain &nbsp;&mdash;&nbsp; entities and enums, no behaviour beyond invariants",
                  40, 130, 700, 200, "#666666")
    stacks['dom'] = D.Stack(44, gap=22)

    page.flow_node("d_control", D.card("ControlDefinition", [
        "Guid Id &bull; string Benchmark &bull; string VendorReference",
        "ControlLevel Level&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// L1 | L2</i>",
        "string Title &bull; string Description &bull; string Rationale",
        "Severity Severity&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// Low | Medium | High | Critical</i>",
        "string Domain&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// Exchange Online, Entra ID, &hellip;</i>",
        "string AuditProcedure&nbsp;&nbsp;<i>// verbatim \"Audit by\"</i>",
        "string RemediationProcedure&nbsp;<i>// verbatim \"Remediation\"</i>",
        "string UserImpact &bull; string? RequiredLicence",
        "string CisCriticalSecurityControl",
        "string NistCsfFunction &bull; string NistCsfCategory",
        "int RiskWeight (1&ndash;10) &bull; int EffortWeight",
        "bool Enabled",
        "ICollection&lt;ControlAction&gt; Actions",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_action", D.card("ControlAction", [
        "ControlActionKind Kind&nbsp;&nbsp;<i>// Audit | Remediate | Rollback | Snapshot</i>",
        "ExecutorType Executor&nbsp;&nbsp;<i>// PowerShell | MicrosoftGraph | AzureRest |</i>",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// AzureResourceGraph | HttpApi | Manual</i>",
        "string? Module &bull; string? RequiredScopes",
        "string Payload&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// script text or JSON descriptor</i>",
        "string? ParametersJson&nbsp;<i>// {{token}} values + reserved keys</i>",
        "AssertionLogic AssertionLogic&nbsp;<i>// All (default) | Any</i>",
        "ICollection&lt;AssertionRule&gt; AssertionRules",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_rule", D.card("AssertionRule", [
        "string Path&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// \"\" | Prop | a.b | value[0].x | value[*].y</i>",
        "AssertionOperator Operator",
        "string? Expected &bull; string? Secondary",
        "string FailureMessage&nbsp;<i>// {actual} {expected} {secondary} {path} {count}</i>",
        "string Hint&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// the required action shown to the user</i>",
        "int Order",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_tenant", D.card("TenantConnection &bull; Subscription &bull; Tier", [
        "string DisplayName &bull; string TenantId (Guid)",
        "string ClientId &bull; string SecretUri&nbsp;&nbsp;<i>// Key Vault URI only</i>",
        "ExecutionMode ExecutionMode&nbsp;&nbsp;<i>// Live | Simulation</i>",
        "Tier Tier&nbsp;&nbsp;<i>// from the marketplace subscription</i>",
        "Guid[] ExcludedControlIds &bull; Guid[] ExcludedCategoryIds",
        "string[] Skus",
        "MaintenanceWindow? Window &bull; bool HasRemediatedBefore",
        "ICollection&lt;ConnectorHealthCheck&gt; HealthChecks",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_assess", D.card("Assessment &bull; ControlResult", [
        "<b>Assessment</b> TenantId, AssessmentKind Kind, ControlLevel TargetLevel,",
        "&nbsp;&nbsp; AssessmentStatus Status, StartedAt, CompletedAt, PostureScore",
        "<b>ControlResult</b> AssessmentId, ControlDefinitionId, ControlOutcome Outcome,",
        "&nbsp;&nbsp; Reason, RequiredAction, EvidenceJson, Transcript, DurationMs,",
        "&nbsp;&nbsp; ExecutorType, ExecutionMode &nbsp;&mdash;&nbsp; <i>written once, never updated</i>",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_finding", D.card("Finding", [
        "TenantId, ControlDefinitionId, FindingStatus Status,",
        "Severity, Reason, RequiredAction, FirstSeenAt, LastSeenAt,",
        "LatestControlResultId, ICollection&lt;RemediationTask&gt; Tasks",
        "<i>Open &rarr; Approved &rarr; Remediated &rarr; Verified; a regression reopens the same row</i>",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_task", D.card("RemediationTask &bull; RemediationExecution &bull; RemediationBatch", [
        "<b>RemediationTask</b> FindingId, RemediationTaskStatus Status, ImpactTier,",
        "&nbsp;&nbsp; RenderedScript, BlastRadiusJson, bool Reversible, bool RequiresApproval,",
        "&nbsp;&nbsp; int RequiredSignatures, int EstimatedSeconds, Guid? SnapshotId, Guid? BatchId",
        "<b>RemediationExecution</b> TaskId, ExecutionKind Kind (DryRun | Execute | Rollback |",
        "&nbsp;&nbsp; Snapshot), Success, Output, Transcript, DurationMs, ExecutedBy, ExecutedAt",
        "<b>RemediationBatch</b> TenantId, WindowStart, WindowEnd, BatchStatus Status",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_appr", D.card("ApprovalRequest &bull; ApprovalSignature", [
        "<b>ApprovalRequest</b> TaskId, ApprovalStatus Status, int RequiredSignatures,",
        "&nbsp;&nbsp; RequestedBy, RequestedAt, ExpiresAt",
        "<b>ApprovalSignature</b> RequestId, ApproverId, ApprovalDecision Decision,",
        "&nbsp;&nbsp; Comment, SignedAt &nbsp;&mdash;&nbsp; <i>unique (RequestId, ApproverId)</i>",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_snap", D.card("ConfigurationSnapshot", [
        "TaskId, ControlDefinitionId, string Payload&nbsp;&nbsp;<i>// flat JSON of the settings</i>",
        "string Sha256&nbsp;&nbsp;<i>// SHA-256 over the canonical payload</i>",
        "CapturedAt, CapturedBy &nbsp;&mdash;&nbsp; <i>the rollback contract</i>",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_audit", D.card("AuditLogEntry &bull; ServiceEscalation &bull; ConnectorHealthCheck", [
        "<b>AuditLogEntry</b> long Sequence, Actor, AuditAction Action, Subject,",
        "&nbsp;&nbsp; PayloadJson, CorrelationId, OccurredAt, PreviousHash, Hash",
        "<b>ServiceEscalation</b> FindingId, EscalationKind Kind, Sku, Seats,",
        "&nbsp;&nbsp; QuoteReference, RaisedAt",
        "<b>ConnectorHealthCheck</b> TenantId, Workload, bool Healthy, Detail, CheckedAt",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.INFRA, fontsize=11), parent=dom)

    page.flow_node("d_enums", D.card("Enums", [
        "Tier { Tier1, Tier2, Tier3 }",
        "Capability { Assess, Schedule, Advisory, Agentic, Report, Export, ApiAccess }",
        "RemediationMode { Advisory, Agentic }",
        "AdvisoryAcceptance { Pending, Accepted, Deferred, RiskAccepted }",
        "Severity { Low, Medium, High, Critical }",
        "ControlType { PowerShell, GraphApi, Mcp, AzureRest, Manual }",
        "ControlActionKind { Audit, Remediate, Rollback, Snapshot }",
        "AssertionLogic { All, Any }",
        "AssertionOperator { Equals, NotEquals, AllEqual, AnyEqual, IsTrue,",
        "&nbsp;&nbsp; IsFalse, Contains, NotContains, GreaterThan, GreaterThanOrEqual,",
        "&nbsp;&nbsp; LessThan, LessThanOrEqual, Between, IsEmpty, IsNotEmpty, Regex,",
        "&nbsp;&nbsp; CountEquals, CountGreaterThanOrEqual, CountLessThanOrEqual,",
        "&nbsp;&nbsp; CountBetween, Exists, NotExists }",
        "ControlOutcome { Pass, Fail, Error, Manual, Skipped }",
        "ExecutionMode { Live, Simulation }",
        "FindingStatus { Open, Approved, Remediated, Verified }",
        "RemediationTaskStatus { Planned, DryRun, PendingApproval, Approved,",
        "&nbsp;&nbsp; Executing, Executed, Verified, Failed, RolledBack }",
        "ApprovalStatus { Pending, Approved, Rejected, Expired }",
        "ImpactTier { None, Low, Medium, High, Critical }",
        "AssessmentKind { Baseline, Verification }",
    ], mono_lines=True, line_size=9), 26, stacks['dom'], 648, D.box(D.NEUTRAL, fontsize=11), parent=dom)

    page.flow_node("dom_note", D.card("Controls are data, not code", [
        "A control is a row in SQL that carries its benchmark metadata, the verbatim \"Audit by\" and "
        "\"Remediation\" text from the customer's workbook, an executable action bound to a named "
        "executor, and the assertion rules that turn raw output into a pass or fail verdict with a "
        "written reason.",
        "Adding the 60th control, or the 600th, is an <b>insert</b>.",
    ], line_size=10), 26, stacks['dom'], 648, D.note(10), parent=dom)

    # ----------------------------------------------------------- application
    app = project("pr_app", "AgOneSafe.Application &nbsp;&mdash;&nbsp; orchestration, agent policy, assertion evaluation, DTOs, interfaces",
                  790, 130, 1020, 200, "#82b366")
    stacks['app'] = D.Stack(44, gap=22)

    page.flow_node("a_iface", D.card("Declared interfaces (implemented outward, in Infrastructure)", [
        "interface IAgOneSafeDbContext { DbSet&lt;T&gt; &hellip;; Task&lt;int&gt; SaveChangesAsync(ct); }",
        "interface IControlExecutor { ExecutorType ExecutorType { get; }",
        "&nbsp;&nbsp; Task&lt;bool&gt; IsAvailableAsync(ct = default);",
        "&nbsp;&nbsp; Task&lt;ExecutionResult&gt; ExecuteAsync(ExecutionRequest request); }",
        "interface IRemediationAgent { Task&lt;Advisory&gt; AdviseAsync(Finding, ct);",
        "&nbsp;&nbsp; Task&lt;RemediationPlan&gt; PlanAsync(Finding, ct); }",
        "interface IAiClient { Task&lt;T&gt; CompleteAsync&lt;T&gt;(AiPrompt, JsonSchema, ct); }",
        "interface ITierEntitlementService { bool Allows(TenantConnection, Capability);",
        "&nbsp;&nbsp; IQueryable&lt;ControlDefinition&gt; ScopeFor(TenantConnection); }",
        "interface IReportBuilder { Task&lt;Report&gt; BuildAsync(ReportRequest, ct); }",
        "interface ISubscriptionSink { Task ApplyAsync(SubscriptionEvent, ct); }",
        "interface ITokenProvider { Task&lt;string&gt; GetTokenAsync(tenantId, resource, scopes, ct); }",
        "interface ISecretProvider { Task&lt;string&gt; GetSecretAsync(secretUri, ct); }",
        "interface IScanQueue { void Enqueue(ScanRequest); IAsyncEnumerable&lt;ScanRequest&gt; ReadAllAsync(ct); }",
        "interface IAuditLogService { Task AppendAsync(AuditLogEntry, ct); Task&lt;ChainStatus&gt; VerifyChainAsync(); }",
        "interface IAuditMirror { Task MirrorAsync(AuditLogEntry, ct); }",
        "interface IProcurementClient { Task&lt;QuoteReference&gt; CreateQuoteAsync(tenantId, sku, seats, ct); }",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.APP, fontsize=11), parent=app)

    page.flow_node("a_assess", D.card("AssessmentService : IAssessmentService", [
        "Task&lt;AssessmentResultDto&gt; RunAsync(ScanRequest request, ct)",
        "Task&lt;ControlResult&gt; RunForControlAsync(Guid tenantId, Guid controlId, ct)",
        "private Task&lt;IReadOnlyList&lt;ControlDefinition&gt;&gt; LoadControlsAsync(benchmark, ct)",
        "private Task&lt;ControlResult&gt; EvaluateControlAsync(ControlDefinition, ct)",
        "private Task PersistResultsAsync(Assessment, IEnumerable&lt;ControlResult&gt;, ct)",
        "private Task UpsertFindingsAsync(TenantConnection, IEnumerable&lt;ControlResult&gt;, ct)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.APP, fontsize=11), parent=app)

    page.flow_node("a_eval", D.card("AssertionEvaluator &bull; JsonPathResolver &bull; OperatorRegistry &bull; FailureMessageFormatter", [
        "AssertionOutcome Evaluate(string json, IReadOnlyList&lt;AssertionRule&gt; rules, AssertionLogic logic)",
        "JsonNode? JsonPathResolver.Resolve(JsonNode root, string path)&nbsp;&nbsp;<i>// incl. [*] projections</i>",
        "bool OperatorRegistry.Apply(AssertionOperator op, JsonNode? actual, string? expected, string? secondary)",
        "string FailureMessageFormatter.Format(string template, object? actual, string? expected,",
        "&nbsp;&nbsp; string? secondary, string path, int count)",
        "record AssertionOutcome(ControlOutcome Outcome, string Reason, string RequiredAction)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.EVAL, fontsize=11), parent=app)

    page.flow_node("a_remed", D.card("RemediationService : IRemediationService", [
        "Task&lt;RemediationTask&gt; PlanAsync(Guid findingId, ct)",
        "Task&lt;RemediationExecution&gt; DryRunAsync(Guid taskId, ct)",
        "Task&lt;ApprovalRequest&gt; RequestApprovalAsync(Guid taskId, ct)",
        "Task&lt;RemediationExecution&gt; ExecuteAsync(Guid taskId, ct)",
        "Task&lt;RemediationExecution&gt; RollbackAsync(Guid taskId, ct)",
        "Task&lt;RemediationBatch&gt; QueueBatchAsync(Guid tenantId, Guid[] taskIds, Guid windowId, ct)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.APP, fontsize=11), parent=app)

    page.flow_node("a_agent", D.card("AiRemediationAgent : IRemediationAgent", [
        "Task&lt;Advisory&gt; AdviseAsync(Finding finding, ct)&nbsp;&nbsp;<i>// Tier 2+</i>",
        "Task&lt;RemediationPlan&gt; PlanAsync(Finding finding, ct)&nbsp;&nbsp;<i>// Tier 3</i>",
        "AiPrompt BuildContext(control, result, mappings, tenantLicences)",
        "bool ValidatePlan(RemediationPlan plan, ControlDefinition control)",
        "IReadOnlyList&lt;RemediationStep&gt; BuildSteps(ControlDefinition control)",
        "string RenderScript(ControlAction action, IDictionary&lt;string,string&gt; parameters)",
        "ImpactTier DeriveImpactTier(Severity severity, string userImpact, bool destructive)",
        "bool RequiresApproval(RemediationPlan plan, AgentPolicyOptions options)",
        "int RequiredSignatures(RemediationPlan plan, AgentPolicyOptions options)",
        "record RemediationPlan(Steps, BlastRadius, RenderedScript, ImpactTier, Reversible,",
        "&nbsp;&nbsp; RequiresApproval, RequiredSignatures, EstimatedSeconds,",
        "&nbsp;&nbsp; AiModelVersion, AiPromptId)",
        "record Advisory(Summary, Impact, Steps, Script?, ExpectedResult, References,",
        "&nbsp;&nbsp; AiModelVersion, AiPromptId, GeneratedAt)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.APP, fontsize=11), parent=app)

    page.flow_node("a_support", D.card("BlastRadiusAnalyzer &bull; ApprovalService &bull; SnapshotService &bull; ParameterRenderer &bull; LicenceGate", [
        "BlastRadius BlastRadiusAnalyzer.Analyze(string evidenceJson, IDictionary&lt;string,string&gt; parameters)",
        "Task&lt;ApprovalRequest&gt; ApprovalService.RequestAsync(RemediationTask task, int requiredSignatures, ct)",
        "Task&lt;ApprovalRequest&gt; ApprovalService.RecordDecisionAsync(Guid requestId, ApprovalDecision d,",
        "&nbsp;&nbsp; string approverId, string? comment, ct)&nbsp;&nbsp;<i>// rejects a repeat approverId</i>",
        "bool ApprovalService.IsSatisfied(ApprovalRequest request)",
        "Task&lt;ConfigurationSnapshot&gt; SnapshotService.CaptureAsync(RemediationTask task, ct)",
        "Task&lt;bool&gt; SnapshotService.VerifyAsync(ConfigurationSnapshot snapshot, ct)",
        "string SnapshotService.ResolveTokens(string rollbackPayload, ConfigurationSnapshot snapshot)",
        "string ParameterRenderer.Render(string payload, IDictionary&lt;string,string&gt; parameters)",
        "string PayloadSanitizer.SanitizeForPowerShell(string value)&nbsp;&nbsp;<i>// allow-list</i>",
        "LicenceDecision LicenceGate.Evaluate(string? requiredLicence, IReadOnlyCollection&lt;string&gt; skus)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.APP, fontsize=11), parent=app)

    page.flow_node("a_new", D.card("AdvisoryService &bull; TierEntitlementService &bull; ReportBuilder", [
        "Task&lt;Advisory&gt; AdvisoryService.CreateAsync(Finding, AiResponse, ct)",
        "Task AdvisoryService.RecordAcceptanceAsync(id, Acceptance, actor, ct)",
        "bool TierEntitlementService.Allows(TenantConnection tenant, Capability cap)",
        "IQueryable&lt;ControlDefinition&gt; TierEntitlementService.ScopeFor(tenant)",
        "&nbsp;&nbsp;<i>// tier controls minus tenant exclusions, resolved once per assessment</i>",
        "Task&lt;Report&gt; ReportBuilder.BuildAsync(ReportRequest request, ct)",
        "&nbsp;&nbsp;<i>// posture, per-control results, advisories, changes, framework coverage</i>",
        "enum Capability { Assess, Schedule, Advisory, Agentic, Report, Export, ApiAccess }",
        "enum RemediationMode { Advisory, Agentic }",
        "enum ControlType { PowerShell, GraphApi, Mcp, AzureRest, Manual }",
        "enum Tier { Tier1, Tier2, Tier3 }",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.APP, fontsize=11), parent=app)

    page.flow_node("a_score", D.card("PostureScoreCalculator &bull; AuditLogService &bull; ServiceEscalationService", [
        "PostureScore PostureScoreCalculator.Compute(IEnumerable&lt;ControlResult&gt; results)",
        "IReadOnlyDictionary&lt;string,double&gt; ByDomain(&hellip;) / ByNistFunction(&hellip;)",
        "Task AuditLogService.AppendAsync(AuditLogEntry entry, ct)&nbsp;&nbsp;<i>// hash chain</i>",
        "Task&lt;ChainStatus&gt; AuditLogService.VerifyChainAsync(ct)&nbsp;&nbsp;<i>// first broken link</i>",
        "Task&lt;ServiceEscalation&gt; ServiceEscalationService.RaiseAsync(Finding finding, string reason, ct)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.EVAL, fontsize=11), parent=app)

    page.flow_node("a_options", D.card("Options &amp; DTOs", [
        "class AgentPolicyOptions { RequireApprovalOnFirstRemediation, ApprovalThreshold,",
        "&nbsp;&nbsp; MultiSignatureThreshold, LargeBlastRadiusThreshold, DryRunRequiredBeforeExecute,",
        "&nbsp;&nbsp; MaxConcurrentRemediations, DefaultActionTimeoutSeconds }",
        "class ScanOptions { MaxConcurrency = 8, ControlTimeoutSeconds }",
        "record ExecutionRequest(&hellip;) &bull; record ExecutionResult(&hellip;)",
        "record ScanRequest(Guid TenantId, ControlLevel TargetLevel, AssessmentKind Kind, Guid? ControlId)",
        "record BlastRadius(int TenantWide, int Users, int Resources, int Policies,",
        "&nbsp;&nbsp; IReadOnlyList&lt;ImpactedObject&gt; Objects)",
        "record ImpactedObject(string Name, string? CurrentValue, string? ProposedValue)",
        "record PostureScore(double Value, double PassedWeight, double FailedWeight, int Excluded)",
        "record AssessmentResultDto(&hellip;) &bull; record GapAnalysisRowDto(&hellip;)",
    ], mono_lines=True, line_size=9), 26, stacks['app'], 968, D.box(D.NEUTRAL, fontsize=11), parent=app)

    page.flow_node("a_note", D.card("Control-agnostic by construction", [
        "The engine has no knowledge of Safe Links, of storage accounts, or of Conditional Access. "
        "It knows how to <b>(1)</b> read a control's action out of SQL, <b>(2)</b> hand it to whichever "
        "executor the action names, <b>(3)</b> apply the control's own assertions to whatever JSON comes "
        "back, and <b>(4)</b> record the verdict, the reason and the required action.",
    ], line_size=10), 26, stacks['app'], 968, D.note(10), parent=app)

    # -------------------------------------------------------- infrastructure
    inf = project("pr_inf", "AgOneSafe.Infrastructure &nbsp;&mdash;&nbsp; EF Core, executors, emulator, catalog, Key Vault, Pax8, hosted workers",
                  1860, 130, 900, 200, "#d6b656")
    stacks['inf'] = D.Stack(44, gap=22)

    page.flow_node("i_db", D.card("AgOneSafeDbContext : DbContext, IAgOneSafeDbContext", [
        "OnModelCreating &mdash; unique (Benchmark, VendorReference),",
        "unique (RequestId, ApproverId), value converters for enums,",
        "append-only configuration for AuditLogEntries",
        "UseSqlite by default; UseSqlServer is a one-line switch",
        "queries order by the monotonic key, because SQLite cannot",
        "sort DateTimeOffset",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.INFRA, fontsize=11), parent=inf)

    page.flow_node("i_exec", D.card("Executors : IControlExecutor", [
        "<b>PowerShellExecutor</b> &mdash; scratch .ps1, pwsh child process, env-var secret,",
        "&nbsp;&nbsp; hard kill on timeout, trailing-JSON scan, script deleted in finally",
        "<b>MicrosoftGraphExecutor</b> &mdash; descriptor &rarr; HttpClient(\"graph\")",
        "<b>AzureRestExecutor</b> &mdash; descriptor &rarr; HttpClient(\"arm\"), Lighthouse",
        "<b>AzureResourceGraphExecutor</b> &mdash; KQL POST + $skipToken paging",
        "<b>HttpApiExecutor</b> &mdash; partner APIs, base address from configuration",
        "<b>ManualExecutor</b> &mdash; returns Outcome.Manual with the instructions",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.EXEC, fontsize=11), parent=inf)

    page.flow_node("i_emu", D.card("Tenant emulator (Simulation mode)", [
        "<b>AgTenantEmulator.psm1</b> &mdash; CommandNotFoundAction handler",
        "<b>EmulatorStateStore</b> &mdash; load / merge / save tenant-seed.json",
        "<b>EmulatorSeedMerger.Merge(JsonObject emulatorState)</b> &mdash; deep merge",
        "read verbs return the stored object; write verbs merge named",
        "parameters back, so the state is genuinely mutated",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.WARN, fontsize=11), parent=inf)

    page.flow_node("i_cat", D.card("Catalog &amp; import", [
        "<b>CatalogLoader.LoadPacksAsync(path, ct) &rarr; CatalogLoadReport</b>",
        "&nbsp;&nbsp; upsert on (Benchmark, VendorReference); idempotent",
        "<b>WorkbookImporter.ImportAsync(Stream, benchmark, ct) &rarr; ImportReport</b>",
        "&nbsp;&nbsp; headers by name; verbatim text; one read-only pipeline &rarr; audit action;",
        "&nbsp;&nbsp; rewrites a trailing | fl; never invents assertions",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.INFRA, fontsize=11), parent=inf)

    page.flow_node("i_ai", D.card("AI, marketplace and MCP clients", [
        "<b>AiClient : IAiClient</b> &mdash; the in-house AI service",
        "&nbsp;&nbsp; schema-validated responses; prompt, response, model version and",
        "&nbsp;&nbsp; latency persisted with the task; no secrets in a prompt",
        "<b>McpExecutor : IControlExecutor</b> &mdash; tool discovery per server, then",
        "&nbsp;&nbsp; the named tool call with schema-checked arguments",
        "<b>SubscriptionSink : ISubscriptionSink</b> &mdash; applies the marketplace",
        "&nbsp;&nbsp; hand-off: tenant, tier, subscription state",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.WARN, fontsize=11), parent=inf)

    page.flow_node("i_sec", D.card("Secrets, tokens, procurement, health", [
        "<b>KeyVaultSecretProvider : ISecretProvider</b> &mdash; GetSecretAsync(uri, ct)",
        "<b>ClientCredentialsTokenProvider : ITokenProvider</b>",
        "&nbsp;&nbsp; MVP throws a clear error rather than pretending; register an",
        "&nbsp;&nbsp; Azure.Identity-backed provider to switch into Live mode",
        "<b>Pax8McpClient : IProcurementClient</b> &mdash; CreateQuoteAsync(&hellip;)",
        "&nbsp;&nbsp; posts a local quote reference until the MCP connector is configured",
        "<b>PurviewAuditMirror : IAuditMirror</b> &mdash; MirrorAsync(entry, ct)",
        "<b>ConnectorHealthProbe</b> &mdash; ProbeAsync(tenant, workload, ct)",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.INFRA, fontsize=11), parent=inf)

    page.flow_node("i_workers", D.card("Hosted workers", [
        "<b>ScanWorker : BackgroundService</b> &mdash; drains IScanQueue, one scope per scan",
        "<b>MaintenanceWindowWorker : BackgroundService</b> &mdash; PeriodicTimer(1 min),",
        "&nbsp;&nbsp; due batches, per-task try/catch",
        "<b>ChannelScanQueue : IScanQueue</b> &mdash; Channel&lt;ScanRequest&gt;",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.WORKER, fontsize=11), parent=inf)

    page.flow_node("i_di", D.card("Composition root &mdash; AddInfrastructure(IServiceCollection, IConfiguration)", [
        "services.AddDbContext&lt;AgOneSafeDbContext&gt;(o =&gt; o.UseSqlite(cs));",
        "services.AddScoped&lt;IAgOneSafeDbContext&gt;(sp =&gt; sp.GetRequiredService&lt;AgOneSafeDbContext&gt;());",
        "services.AddScoped&lt;IControlExecutor, PowerShellExecutor&gt;();",
        "services.AddScoped&lt;IControlExecutor, MicrosoftGraphExecutor&gt;();",
        "services.AddScoped&lt;IControlExecutor, AzureRestExecutor&gt;();",
        "services.AddScoped&lt;IControlExecutor, AzureResourceGraphExecutor&gt;();",
        "services.AddScoped&lt;IControlExecutor, HttpApiExecutor&gt;();",
        "services.AddScoped&lt;IControlExecutor, ManualExecutor&gt;();",
        "services.AddScoped&lt;ControlExecutorRegistry&gt;();&nbsp;&nbsp;<i>// resolves by ExecutorType</i>",
        "services.AddScoped&lt;IRemediationAgent, PolicyDrivenRemediationAgent&gt;();",
        "services.Configure&lt;AgentPolicyOptions&gt;(config.GetSection(\"AgentPolicy\"));",
        "services.AddHostedService&lt;ScanWorker&gt;();",
        "services.AddHostedService&lt;MaintenanceWindowWorker&gt;();",
    ], mono_lines=True, line_size=9), 26, stacks['inf'], 848, D.box(D.NEUTRAL, fontsize=11), parent=inf)

    page.flow_node("i_note", D.card("One registration per runtime", [
        "Supporting a new runtime is one class implementing <b>IControlExecutor</b> plus one DI "
        "registration. Neither requires touching the scan engine, the remediation pipeline, the "
        "safety gates or the UI.",
    ], line_size=10), 26, stacks['inf'], 848, D.note(10), parent=inf)

    # -------------------------------------------------------------- web/tests
    web = project("pr_web", "AgOneSafe.Web &nbsp;&mdash;&nbsp; MVC UI, controllers, auth",
                  2810, 130, 550, 200, "#6c8ebf")
    stacks['web'] = D.Stack(44, gap=22)

    page.flow_node("w_ctrls", D.card("Controllers", [
        "TenantsController",
        "AssessmentsController",
        "FindingsController",
        "RemediationController",
        "ApprovalsController",
        "ReportsController",
        "CatalogController",
        "AuditController",
        "<i>each action is role-gated with</i>",
        "<i>[Authorize(Roles = &hellip;)]</i>",
    ], mono_lines=True, line_size=9), 26, stacks['web'], 498, D.box(D.UI, fontsize=11), parent=web)

    page.flow_node("w_views", D.card("Views &amp; pages", [
        "Tenant onboarding + connector health",
        "Assessment run / status / detail",
        "Control evidence: outcome, rendered",
        "&nbsp;&nbsp; reason, exact command that ran",
        "Gap analysis + roadmap",
        "Remediation plan &amp; blast-radius preview",
        "Approval queue with signature history",
        "Audit log + Verify chain",
        "Catalog browser + workbook import report",
    ], line_size=9), 26, stacks['web'], 498, D.box(D.UI, fontsize=11), parent=web)

    page.flow_node("w_appdata", D.card("App_Data", [
        "catalog/*.json&nbsp;&nbsp;&nbsp;&nbsp;<i>// control packs, one per section</i>",
        "emulator/tenant-seed.json&nbsp;<i>// Simulation state</i>",
        "onboarding/*.ps1&nbsp;&nbsp;<i>// consent script generator</i>",
    ], mono_lines=True, line_size=9), 26, stacks['web'], 498, D.document(D.DATA, 11), parent=web)

    page.flow_node("w_prog", D.card("Program.cs", [
        "builder.Services.AddInfrastructure(config);",
        "builder.Services.AddApplication();",
        "app.MapControllerRoute(&hellip;);",
        "app.UseAuthentication().UseAuthorization();",
        "on start: CatalogLoader.LoadPacksAsync(App_Data/catalog)",
    ], mono_lines=True, line_size=9), 26, stacks['web'], 498, D.box(D.NEUTRAL, fontsize=11), parent=web)

    page.flow_node("w_tests", D.card("AgOneSafe.Tests &mdash; xUnit", [
        "engine tests run against <b>SQLite in memory</b>",
        "PowerShell tests spawn a <b>real pwsh</b> process",
        "assertion-operator table tests per operator",
        "gate tests: first remediation, thresholds,",
        "&nbsp;&nbsp; distinct approvers, licence refusal",
        "full-loop Simulation test: scan fails &rarr; fix &rarr;",
        "&nbsp;&nbsp; verification passes &rarr; rollback restores",
        "catalog loader idempotency test (upsert twice)",
        "audit chain: VerifyChainAsync detects tampering",
    ], line_size=9), 26, stacks['web'], 498, D.box(D.PASS, fontsize=11), parent=web)

    heights = {}
    for key, group_id in (("dom", dom), ("app", app), ("inf", inf), ("web", web)):
        heights[key] = stacks[key].y - stacks[key].gap + 24
        page.resize(group_id, h=heights[key])

    page.node("dep_note", D.card("Dependency direction", [
        "<b>Domain</b> &larr; <b>Application</b> &larr; <b>Infrastructure</b> &larr; <b>Web</b>",
        "Application depends on Domain only. Infrastructure implements the interfaces Application "
        "declares. Web composes them. Tests reference Infrastructure and Web.",
        "<hr size='1'/>Reversing any arrow here is what would make the engine control-aware &mdash; and "
        "that is the one architectural decision the design exists to protect.",
    ], line_size=10), 2810, 130 + heights["web"] + 30, 550, 0, D.note(10))

    page.edge("pr_app", "pr_domain", "depends on", dep)
    page.edge("pr_inf", "pr_app", "depends on", dep)
    page.edge("pr_web", "pr_inf", "depends on", dep)
    page.edge("i_exec", "a_iface", "implements IControlExecutor", impl,
              waypoints=[(1840, 220)])
    page.edge("i_db", "a_iface", "implements IAgOneSafeDbContext", impl,
              waypoints=[(1830, 190)])

    return page
