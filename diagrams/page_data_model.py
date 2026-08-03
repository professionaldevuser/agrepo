"""Page 6 - data model, table by table, with the lifecycle rules that matter."""

from __future__ import annotations

import drawio_lib as D

PK = "<span style='color:#b8860b'><b>PK</b></span>"
FK = "<span style='color:#1f6fbf'><b>FK</b></span>"
UQ = "<span style='color:#82b366'><b>UQ</b></span>"


def build() -> D.Page:
    page = D.Page("Data model (tables + columns)", width=4160, height=2160)

    page.text("Data model &mdash; a control is a row, and the evidence is the schema",
              40, 18, 1700, 32, D.title(23))
    page.text(
        "One database serves every tenant and all three tiers. Three rules drive the shape: <b>the control library is "
        "shared and the tenant data is segregated</b>, <b>findings outlive assessments</b>, and <b>snapshots are the "
        "rollback contract</b>.",
        40, 52, 2100, 40, D.subtitle(12))

    rel = D.erd_edge()
    rel_opt = D.erd_edge(start="ERzeroToOne", end="ERzeroToMany")

    def table(ident, title, rows, x, y, w, fill=D.INFRA, sub=None):
        h = D.card_height(len(rows), header_lines=2 if sub else 1, line_px=13, base=26)
        page.node(ident, D.card(title, rows, sub=sub, mono_lines=True, line_size=9),
                  x, y, w, h, D.box(fill, fontsize=11))
        return y + h

    # ------------------------------------------------------------- catalogue
    cx, cw = 40, 620
    y = table("t_cd", "ControlDefinitions", [
        f"{PK} Id&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; uniqueidentifier",
        f"{UQ} Framework + ControlReference&nbsp;&nbsp;<i>// loader upsert key</i>",
        f"{FK} ControlCategoryId&nbsp;&nbsp;<i>// Identity, Email, Data, Device, Azure&hellip;</i>",
        "&nbsp;&nbsp;&nbsp; ExecutionType&nbsp;&nbsp;&nbsp;PowerShell | GraphApi | Mcp | AzureRest | Manual",
        "&nbsp;&nbsp;&nbsp; MinimumTier&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Tier1 | Tier2 | Tier3&nbsp;&nbsp;<i>// scope by entitlement</i>",
        "&nbsp;&nbsp;&nbsp; Level&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; L1 | L2",
        "&nbsp;&nbsp;&nbsp; Title, Description, Rationale",
        "&nbsp;&nbsp;&nbsp; Severity&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Low | Medium | High | Critical",
        "&nbsp;&nbsp;&nbsp; Domain&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Exchange Online, Entra ID, Azure, &hellip;",
        "&nbsp;&nbsp;&nbsp; AuditProcedure&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// verbatim \"Audit by\"</i>",
        "&nbsp;&nbsp;&nbsp; RemediationProcedure&nbsp;<i>// verbatim \"Remediation\"</i>",
        "&nbsp;&nbsp;&nbsp; UserImpact&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// feeds impact tier + preview</i>",
        "&nbsp;&nbsp;&nbsp; RequiredLicence&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// the licence gate reads this</i>",
        "&nbsp;&nbsp;&nbsp; CisCriticalSecurityControl",
        "&nbsp;&nbsp;&nbsp; NistCsfFunction, NistCsfCategory",
        "&nbsp;&nbsp;&nbsp; RiskWeight (1&ndash;10), EffortWeight",
        "&nbsp;&nbsp;&nbsp; Enabled&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// shrinks the consent ask when false</i>",
    ], cx, 130, cw, sub="one workbook row")

    y = table("t_ca", "ControlActions", [
        f"{PK} Id",
        f"{FK} ControlDefinitionId",
        "&nbsp;&nbsp;&nbsp; Kind&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Audit | Remediate | Rollback | Snapshot",
        "&nbsp;&nbsp;&nbsp; Executor&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; PowerShell | MicrosoftGraph | AzureRest |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; AzureResourceGraph | HttpApi | Manual",
        "&nbsp;&nbsp;&nbsp; Module&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ExchangeOnline | Teams | SharePoint | &hellip;",
        "&nbsp;&nbsp;&nbsp; RequiredScopes&nbsp;<i>// least-privilege consent list is built from these</i>",
        "&nbsp;&nbsp;&nbsp; Payload&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// script text, or JSON request descriptor</i>",
        "&nbsp;&nbsp;&nbsp; ParametersJson&nbsp;<i>// {{token}} values + reserved analyzer keys</i>",
        "&nbsp;&nbsp;&nbsp; AssertionLogic&nbsp; All (default) | Any",
    ], cx, y + 40, cw, sub="the executable step")

    y = table("t_ar", "AssertionRules", [
        f"{PK} Id",
        f"{FK} ControlActionId",
        "&nbsp;&nbsp;&nbsp; Path&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// \"\" | Prop | a.b | value[0].x | value[*].y</i>",
        "&nbsp;&nbsp;&nbsp; Operator&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// 23 operators, none control-specific</i>",
        "&nbsp;&nbsp;&nbsp; Expected, Secondary&nbsp;<i>// Secondary is the upper bound of Between</i>",
        "&nbsp;&nbsp;&nbsp; FailureMessage&nbsp;<i>// becomes ControlResult.Reason</i>",
        "&nbsp;&nbsp;&nbsp; Hint&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// becomes ControlResult.RequiredAction</i>",
        "&nbsp;&nbsp;&nbsp; Order",
    ], cx, y + 40, cw, sub="pass / fail with a written reason")

    page.node("cat_note", D.card("Why verbatim text and executable payload are separate columns", [
        "An analyst needs the CIS author's wording, including portal click-paths; the engine needs "
        "something that emits JSON. Conflating them means either the analyst loses the source text or "
        "the engine gets a payload it cannot parse.",
    ], line_size=10), cx, y + 40, cw, 100, D.note(10))

    # ------------------------------------------------------------ tenant/scan
    tx, tw = 720, 620
    y = table("t_tc", "TenantConnections", [
        f"{PK} Id",
        "&nbsp;&nbsp;&nbsp; DisplayName, TenantId (Guid), ClientId",
        "&nbsp;&nbsp;&nbsp; SecretUri&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// Key Vault URI &mdash; never the value</i>",
        "&nbsp;&nbsp;&nbsp; ExecutionMode&nbsp;&nbsp;Live | Simulation",
        "&nbsp;&nbsp;&nbsp; TargetLevel&nbsp;&nbsp;&nbsp;&nbsp;L1 | L2",
        "&nbsp;&nbsp;&nbsp; SkusJson&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// what the licence gate compares against</i>",
        "&nbsp;&nbsp;&nbsp; MaintenanceWindow",
        "&nbsp;&nbsp;&nbsp; HasRemediatedBefore&nbsp;<i>// drives the first-remediation gate</i>",
    ], tx, 130, tw, fill=D.UI, sub="one customer tenant")

    y = table("t_chc", "ConnectorHealthChecks", [
        f"{PK} Id",
        f"{FK} TenantConnectionId",
        "&nbsp;&nbsp;&nbsp; Workload&nbsp;&nbsp;&nbsp; Graph | ExchangeOnline | Teams | SharePoint | ARM",
        "&nbsp;&nbsp;&nbsp; Healthy, Detail, CheckedAt",
    ], tx, y + 40, tw, fill=D.UI, sub="reachability + consent probes")

    y = table("t_as", "Assessments", [
        f"{PK} Id",
        f"{FK} TenantConnectionId",
        "&nbsp;&nbsp;&nbsp; Kind&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Baseline | Verification",
        "&nbsp;&nbsp;&nbsp; TargetLevel, Status&nbsp;&nbsp;Queued | Running | Completed | Failed",
        "&nbsp;&nbsp;&nbsp; StartedAt, CompletedAt",
        "&nbsp;&nbsp;&nbsp; PostureScore, PassedWeight, FailedWeight, ExcludedCount",
    ], tx, y + 40, tw, fill=D.APP, sub="baseline + verification scans")

    y = table("t_cr", "ControlResults", [
        f"{PK} Id",
        f"{FK} AssessmentId&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;{FK} ControlDefinitionId",
        "&nbsp;&nbsp;&nbsp; Outcome&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Pass | Fail | Error | Manual | Skipped",
        "&nbsp;&nbsp;&nbsp; Reason&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// rendered failure message</i>",
        "&nbsp;&nbsp;&nbsp; RequiredAction&nbsp;&nbsp;<i>// the rule's hint</i>",
        "&nbsp;&nbsp;&nbsp; EvidenceJson&nbsp;&nbsp;&nbsp;&nbsp;<i>// exactly what the tenant returned</i>",
        "&nbsp;&nbsp;&nbsp; Transcript&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// the exact command that ran</i>",
        "&nbsp;&nbsp;&nbsp; ExecutorType, ExecutionMode, DurationMs, ExecutedAt",
        "<i>immutable evidence &mdash; inserted once, never updated</i>",
    ], tx, y + 40, tw, fill=D.APP, sub="one row per control per scan")

    page.node("scan_note", D.card("Findings outlive assessments", [
        "A scan produces ControlResult rows, which are immutable evidence. A failure is promoted into "
        "a <b>Finding</b>, which persists across scans so the "
        "<b>Open &rarr; Approved &rarr; Remediated &rarr; Verified</b> lifecycle and its audit trail survive.",
        "A control that starts passing again closes its finding as <b>Verified</b>; a control that "
        "regresses <b>reopens the same finding</b> rather than creating a duplicate.",
    ], line_size=10), tx, y + 40, tw, 130, D.note(10))

    # ---------------------------------------------------------------- finding
    fx, fw = 1400, 620
    y = table("t_f", "Findings", [
        f"{PK} Id",
        f"{FK} TenantConnectionId&nbsp;&nbsp;&nbsp;{FK} ControlDefinitionId",
        f"{FK} LatestControlResultId&nbsp;&nbsp;<i>// current evidence</i>",
        "&nbsp;&nbsp;&nbsp; Status&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Open | Approved | Remediated | Verified",
        "&nbsp;&nbsp;&nbsp; Severity, Reason, RequiredAction",
        "&nbsp;&nbsp;&nbsp; FirstSeenAt, LastSeenAt, VerifiedAt",
        "&nbsp;&nbsp;&nbsp; ReopenCount&nbsp;&nbsp;&nbsp;<i>// regressions, not duplicates</i>",
    ], fx, 130, fw, fill=D.FAILC, sub="the gap that survives a re-scan")

    y = table("t_se", "ServiceEscalations", [
        f"{PK} Id",
        f"{FK} FindingId",
        "&nbsp;&nbsp;&nbsp; Kind&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Licence | Service",
        "&nbsp;&nbsp;&nbsp; Sku, Seats, Reason",
        "&nbsp;&nbsp;&nbsp; QuoteReference&nbsp;<i>// Pax8 MCP, or a local reference in the MVP</i>",
        "&nbsp;&nbsp;&nbsp; RaisedAt, RaisedBy",
    ], fx, y + 40, fw, fill=D.WARN, sub="licence / service gaps")

    y = table("t_cs", "ConfigurationSnapshots", [
        f"{PK} Id",
        f"{FK} RemediationTaskId&nbsp;&nbsp;&nbsp;{FK} ControlDefinitionId",
        "&nbsp;&nbsp;&nbsp; Payload&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// flat JSON of the settings the fix changes</i>",
        "&nbsp;&nbsp;&nbsp; Sha256&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// verified again before any restore</i>",
        "&nbsp;&nbsp;&nbsp; CapturedAt, CapturedBy",
        "<i>captured immediately before the write, never from a cached read</i>",
    ], fx, y + 40, fw, fill=D.PASS, sub="the rollback point")

    page.node("snap_note", D.card("Snapshots are the rollback contract", [
        "Before any write, the agent re-reads the settings the fix is about to change and stores them "
        "with a SHA-256 hash. Rollback replays the control's rollback payload with those captured "
        "values substituted, and <b>refuses to run if the hash no longer matches</b> the stored state.",
        "The snapshot is the audit action's own output, so its top-level properties are exactly the "
        "<b>{{token}}</b> names available to the rollback payload.",
    ], line_size=10), fx, y + 40, fw, 140, D.note(10))

    # ------------------------------------------------------------ remediation
    rx, rw = 2080, 620
    y = table("t_rt", "RemediationTasks", [
        f"{PK} Id",
        "&nbsp;&nbsp;&nbsp; Mode&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Advisory | Agentic&nbsp;&nbsp;<i>// Tier 2+ / Tier 3</i>",
        "&nbsp;&nbsp;&nbsp; AiModelVersion, AiPromptId&nbsp;&nbsp;<i>// the plan is attributable</i>",
        f"{FK} FindingId&nbsp;&nbsp;&nbsp;{FK} RemediationBatchId (null)",
        f"{FK} ConfigurationSnapshotId (null until execution)",
        "&nbsp;&nbsp;&nbsp; Status&nbsp;&nbsp;&nbsp; Planned | DryRun | PendingApproval | Approved |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Executing | Executed | Verified | Failed | RolledBack",
        "&nbsp;&nbsp;&nbsp; ImpactTier&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// derived from severity + user impact</i>",
        "&nbsp;&nbsp;&nbsp; RenderedScript&nbsp;&nbsp;<i>// byte-for-byte what will run</i>",
        "&nbsp;&nbsp;&nbsp; BlastRadiusJson&nbsp;<i>// counters + impacted objects</i>",
        "&nbsp;&nbsp;&nbsp; Reversible&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// false &rarr; approver warned up front</i>",
        "&nbsp;&nbsp;&nbsp; RequiresApproval, RequiredSignatures",
        "&nbsp;&nbsp;&nbsp; EstimatedSeconds&nbsp;<i>// maintenance-window planning</i>",
    ], rx, 130, rw, fill=D.WARN, sub="one proposed fix")

    y = table("t_re", "RemediationExecutions", [
        f"{PK} Id",
        f"{FK} RemediationTaskId",
        "&nbsp;&nbsp;&nbsp; Kind&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; DryRun | Snapshot | Execute | Rollback",
        "&nbsp;&nbsp;&nbsp; Success, Output, Transcript, DurationMs",
        "&nbsp;&nbsp;&nbsp; ExecutedBy, ExecutedAt",
    ], rx, y + 40, rw, fill=D.WARN, sub="every attempt, including rehearsals")

    y = table("t_apr", "ApprovalRequests", [
        f"{PK} Id",
        f"{FK} RemediationTaskId",
        "&nbsp;&nbsp;&nbsp; Status&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; Pending | Approved | Rejected | Expired",
        "&nbsp;&nbsp;&nbsp; RequiredSignatures&nbsp;<i>// 1, or 2 for critical / destructive</i>",
        "&nbsp;&nbsp;&nbsp; RequestedBy, RequestedAt, ExpiresAt",
    ], rx, y + 40, rw, fill=D.GATE, sub="the human gate")

    y = table("t_asig", "ApprovalSignatures", [
        f"{PK} Id",
        f"{FK} ApprovalRequestId",
        f"{UQ} (ApprovalRequestId, ApproverId)&nbsp;&nbsp;<i>// enforces \"distinct\"</i>",
        "&nbsp;&nbsp;&nbsp; Decision&nbsp;&nbsp;Approved | Rejected",
        "&nbsp;&nbsp;&nbsp; Comment, SignedAt",
        "<i>the signer holds the Approver role and must not be the</i>",
        "<i>Admin who requested the task &mdash; separation of duties</i>",
    ], rx, y + 40, rw, fill=D.GATE, sub="who signed, and when")

    y = table("t_rb", "RemediationBatches", [
        f"{PK} Id",
        f"{FK} TenantConnectionId",
        "&nbsp;&nbsp;&nbsp; WindowStart, WindowEnd",
        "&nbsp;&nbsp;&nbsp; Status&nbsp;&nbsp;Queued | Running | Completed | PartiallyFailed",
    ], rx, y + 40, rw, fill=D.WORKER, sub="a wave inside a maintenance window")

    # ---------------------------------------------- marketplace, tiers, output
    nx, nw = 2760, 620
    y = table("t_sub", "Subscriptions", [
        f"{PK} Id",
        f"{UQ} MarketplaceSubscriptionRef&nbsp;&nbsp;<i>// from AG ONE</i>",
        f"{FK} TenantConnectionId",
        "&nbsp;&nbsp;&nbsp; ProductCode&nbsp;&nbsp;&nbsp;\"AG-ONE-SAFE\"",
        f"{FK} TierId&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Tier1 | Tier2 | Tier3",
        "&nbsp;&nbsp;&nbsp; Status&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Active | Suspended | Cancelled",
        "&nbsp;&nbsp;&nbsp; PurchasedBy, PurchasedAt, RenewsAt",
        "<i>written by the hand-off from AG ONE; the platform never</i>",
        "<i>bills, it only reads the entitlement</i>",
    ], nx, 130, nw, fill=D.EVAL, sub="what the customer bought")

    y = table("t_tier", "Tiers &bull; TierCapabilities", [
        f"{PK} Id&nbsp;&nbsp;&nbsp;&nbsp;Tier1 | Tier2 | Tier3",
        "&nbsp;&nbsp;&nbsp; Name, Description, DisplayOrder",
        "<b>TierCapabilities</b>",
        f"{FK} TierId&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;",
        "&nbsp;&nbsp;&nbsp; Capability&nbsp;&nbsp;Assess | Schedule | Advisory | Agentic |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Report | Export | ApiAccess",
        "&nbsp;&nbsp;&nbsp; Limits&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// assessments per month, retention</i>",
        "<i>one row per capability per tier &mdash; adding a tier or moving a</i>",
        "<i>capability between tiers is data, not a release</i>",
    ], nx, y + 40, nw, fill=D.UI, sub="what each tier unlocks")

    y = table("t_cat", "ControlCategories &bull; FrameworkMappings", [
        "<b>ControlCategories</b>",
        f"{PK} Id &bull; Name &bull; Description &bull; DisplayOrder",
        "<i>e.g. Identity &amp; access, Email &amp; collaboration, Data protection,</i>",
        "<i>Device, Azure platform, Logging &amp; monitoring</i>",
        "<b>ControlFrameworkMappings</b>",
        f"{PK} Id&nbsp;&nbsp;&nbsp;{FK} ControlDefinitionId",
        "&nbsp;&nbsp;&nbsp; Framework&nbsp;&nbsp;&nbsp;&nbsp;CIS | NIST_CSF_2 | ISO27001 | &hellip;",
        "&nbsp;&nbsp;&nbsp; Function, Category, Reference, Notes",
        f"{UQ} (ControlDefinitionId, Framework, Reference)",
        "<i>many-to-many, so a NIST mapping can expand without touching</i>",
        "<i>the control or the engine</i>",
    ], nx, y + 40, nw, fill=D.INFRA, sub="grouping and framework mapping")

    y = table("t_adv", "Advisories", [
        f"{PK} Id&nbsp;&nbsp;&nbsp;{FK} FindingId&nbsp;&nbsp;&nbsp;{FK} RemediationTaskId (null)",
        "&nbsp;&nbsp;&nbsp; Summary, Impact, ExpectedResult",
        "&nbsp;&nbsp;&nbsp; StepsJson&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// ordered steps, portal path or cmdlet</i>",
        "&nbsp;&nbsp;&nbsp; Script&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// rendered, copyable, never executed</i>",
        "&nbsp;&nbsp;&nbsp; ReferencesJson&nbsp;<i>// CIS section, NIST mapping, vendor doc</i>",
        "&nbsp;&nbsp;&nbsp; AiModelVersion, AiPromptId, GeneratedAt",
        "&nbsp;&nbsp;&nbsp; Acceptance&nbsp;&nbsp;&nbsp;Pending | Accepted | Deferred | RiskAccepted",
        "&nbsp;&nbsp;&nbsp; AcceptedBy, AcceptedAt, DeferredUntil",
    ], nx, y + 40, nw, fill=D.PASS, sub="advisory remediation output")

    y = table("t_rep", "Reports", [
        f"{PK} Id&nbsp;&nbsp;&nbsp;{FK} TenantConnectionId",
        "&nbsp;&nbsp;&nbsp; Kind&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Posture | Framework | Evidence | Executive",
        "&nbsp;&nbsp;&nbsp; FromUtc, ToUtc, CategoryFilter, Format",
        "&nbsp;&nbsp;&nbsp; Status&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Queued | Building | Ready | Failed",
        "&nbsp;&nbsp;&nbsp; BlobUri, Sha256, GeneratedBy, GeneratedAt, ExpiresAt",
        "<i>built from the assessment results and the audit chain, never</i>",
        "<i>from a separate copy of the truth</i>",
    ], nx, y + 40, nw, fill=D.WARN, sub="generate + download")

    # ------------------------------------------------------------------ audit
    ax, aw = 3440, 600
    y = table("t_al", "AuditLogEntries", [
        f"{PK} Id",
        f"{UQ} Sequence&nbsp;&nbsp;bigint identity &mdash; the monotonic key everything orders by",
        "&nbsp;&nbsp;&nbsp; Actor&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// user, worker or system identity</i>",
        "&nbsp;&nbsp;&nbsp; Action&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;TenantOnboarded | AssessmentStarted |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; AssessmentCompleted | FindingOpened |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; PlanCreated | DryRunCompleted |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; ApprovalRequested | ApprovalSigned |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; SnapshotCaptured | RemediationExecuted |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; RollbackExecuted | CatalogLoaded |",
        "&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; WorkbookImported | MirrorFailed",
        "&nbsp;&nbsp;&nbsp; Subject&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// tenant / control / task the entry is about</i>",
        "&nbsp;&nbsp;&nbsp; PayloadJson&nbsp;&nbsp;&nbsp;&nbsp;<i>// includes the rendered script for a write</i>",
        "&nbsp;&nbsp;&nbsp; CorrelationId&nbsp;&nbsp;<i>// the originating HTTP request</i>",
        "&nbsp;&nbsp;&nbsp; OccurredAt",
        "&nbsp;&nbsp;&nbsp; PreviousHash&nbsp;&nbsp;&nbsp;<i>// Hash of Sequence - 1</i>",
        "&nbsp;&nbsp;&nbsp; Hash&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// SHA256(PreviousHash + canonical(entry))</i>",
        "<i>append-only: the DbContext exposes no update or delete path</i>",
    ], ax, 130, aw, fill=D.EVAL, sub="hash-chained, append-only")

    page.node("audit_note", D.card("Immutable audit", [
        "SHA-256 hash chain over every entry; <b>VerifyChainAsync</b> reports the first broken link; "
        "production mirrors the same records into Purview.",
        "<hr size='1'/>Because every step of the pipeline appends here as it happens, the compliance "
        "evidence is a by-product of doing the work rather than a separate exercise.",
    ], line_size=10), ax, y + 40, aw, 130, D.box(D.EVAL, fontsize=11))

    page.node("sqlite_note", D.card("Deliberate MVP boundary &mdash; SQLite by default", [
        "The sample runs with no infrastructure. <b>UseSqlite</b> becomes <b>UseSqlServer</b> in one "
        "line; note that SQLite cannot sort <b>DateTimeOffset</b>, which is why queries order by the "
        "monotonic key.",
    ], line_size=10), ax, y + 190, aw, 110, D.note(10))

    page.node("segregation", D.card("Tenant and tier segregation in one database", [
        "&#8226; every tenant-owned table carries <b>TenantConnectionId</b>, and the DbContext applies a "
        "<b>global query filter</b> on it, so a query cannot accidentally cross tenants.",
        "&#8226; the <b>control library, categories, tiers and framework mappings are global</b> &mdash; one copy, "
        "reused by every customer, which is what makes 117 controls maintainable.",
        "&#8226; scope is the intersection of <b>the tier's controls</b> and <b>the tenant's exclusions</b>, resolved "
        "once per assessment and recorded with it, so an old assessment still explains itself after a tier change.",
        "&#8226; capability checks (<i>assess / advise / act</i>) are enforced in the application and re-checked at "
        "execution, not just when the request is made.",
        "&#8226; per-tenant row counts stay independent, so a large customer cannot slow a small one: assessments are "
        "queued per tenant with bounded concurrency.",
    ], line_size=10), ax, y + 320, aw, 0, D.box(D.UI, fontsize=11))

    page.node("keys_note", D.card("Keys that carry a rule", [
        f"{UQ} <b>(Benchmark, VendorReference)</b> on ControlDefinitions &mdash; makes the catalog loader "
        "idempotent and re-runnable after a benchmark revision without losing findings history.",
        f"{UQ} <b>(ApprovalRequestId, ApproverId)</b> on ApprovalSignatures &mdash; makes \"two "
        "<u>distinct</u> approvers\" a database constraint, not a code convention.",
        f"{FK} <b>Findings.LatestControlResultId</b> &mdash; the finding points at its current evidence, "
        "while the historical results stay immutable.",
        f"{FK} <b>RemediationTasks.ConfigurationSnapshotId</b> &mdash; null until the moment before the "
        "write, which is exactly when the rollback point is created.",
    ], line_size=10), ax, page.bottom_of("segregation") + 30, aw, 0,
        D.box(D.NEUTRAL, fontsize=11))

    # -------------------------------------------------------------- relations
    page.edge("t_cd", "t_ca", "audit / remediate / rollback / snapshot", rel)
    page.edge("t_ca", "t_ar", "pass-fail rules", rel)
    page.edge("t_tc", "t_chc", "probes", rel)
    page.edge("t_tc", "t_as", "baseline + verification scans", rel)
    page.edge("t_as", "t_cr", "outcomes", rel)
    page.edge("t_cd", "t_cr", "evaluated", rel,
              waypoints=[(680, 200)])
    page.edge("t_cr", "t_f", "latest evidence", rel_opt)
    page.edge("t_tc", "t_f", "gaps", rel, waypoints=[(1360, 180)])
    page.edge("t_f", "t_rt", "fixes", rel)
    page.edge("t_rt", "t_re", "dry run / execute / rollback", rel)
    page.edge("t_rt", "t_apr", "HITL", rel)
    page.edge("t_apr", "t_asig", "signatures", rel)
    page.edge("t_rt", "t_cs", "rollback point", D.erd_edge(start="ERzeroToOne", end="ERone"))
    page.edge("t_rb", "t_rt", "wave", rel)
    page.edge("t_f", "t_se", "licence / services", rel)
    page.edge("t_tc", "t_sub", "subscription + tier", rel,
              waypoints=[(2720, 200)])
    page.edge("t_tier", "t_sub", "entitlement", rel)
    page.edge("t_cat", "t_cd", "category + framework mappings", rel,
              waypoints=[(2740, 700)])
    page.edge("t_f", "t_adv", "advisory", rel)
    page.edge("t_tc", "t_rep", "reports", rel)

    return page
