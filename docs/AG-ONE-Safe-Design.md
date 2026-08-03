---
title: "AG ONE SAFE — Design Document"
subtitle: "Introduction · High Level Diagram · Low Level Diagram · Technical Flow · DB Changes · Resource Management · Delivery Plan"
---

# 1. Introduction

AG ONE SAFE is a product sold through the **AG ONE Marketplace**. A customer subscribes to it,
chooses a tier, connects their own Microsoft tenant, and the platform then measures that tenant
against a shared library of **117 CIS-aligned controls mapped to NIST**, explains every failure in
plain English, remediates it — as advice, or as an approved change the platform makes itself — and
produces a downloadable report.

The journey the rest of this document describes is:

> marketplace subscription (tier) → tenant created in AG ONE → product launched → Entra connector
> and admin consent → predefined controls loaded for the tier → assessment run by control type →
> pass / fail with the reason → remediation, advisory or agentic → report generated and downloaded

Two design decisions shape everything else.

**Controls are data, not code.** A control is a row in the SAFE database carrying its category, its
execution type (PowerShell, Graph API or MCP), its framework mappings, the check to run, the rules
that turn raw output into a pass or a fail with a written reason, and the remediation and rollback
payloads. The engine has no knowledge of any specific control: it reads the control, hands it to the
runtime the control names, applies the control's own rules to whatever JSON comes back, and records
the verdict. The 117 controls are authored once and reused by every customer; the 118th, or the
600th, is an insert. Supporting a new provider means adding one runtime class — or, for anything that
exposes an MCP endpoint, nothing at all.

**Nothing changes a customer tenant without a named human.** Assessment only reads. Advisory
remediation produces words. Agentic remediation is planned by the in-house AI, validated against the
control's own published payload, gated by tier and policy, signed by an **Approver** who is not the
requesting **Admin**, and executed only after the current settings have been captured and
fingerprinted as a rollback point.

**Roles.** There are exactly two: **Admin** and **Approver**. The Admin onboards the tenant, consents,
confirms scope, **runs assessments**, reads results, requests advisory or agentic remediation, and
downloads reports. The Approver signs — or rejects — an agentic change, and can order a rollback. An
Admin cannot approve their own request.

**Tiers.** One product, three tiers, one database. Tier 1 assesses and reports. Tier 2 adds advisory
remediation and scheduled re-assessment. Tier 3 adds agentic remediation with approval, verification
and rollback. The tier comes from the marketplace subscription and is enforced when a capability is
requested *and* again when a change is about to be written.

**What this document contains.** The high-level view for a first conversation; the low-level view for
whoever builds it; the end-to-end technical flow with the rules and contracts behind each step; the
database changes; the platform resources and the people needed, traced to the requirements; and an
end-to-end delivery plan.

**Naming note.** Type and member names here are the design's own naming. Where implementation code
differs, the code is authoritative.

---

# 2. High Level Diagram

## 2.1 What it does

![Executive view — marketplace to report, the two roles, the three tiers, and the remediation modes](../diagrams/exports/00-executive-view.png){width=6.4in}

- **Subscribe** — the customer picks AG ONE SAFE in the AG ONE Marketplace and chooses a tier. The
  subscription creates their tenant and lists the product for launch.
- **Onboard** — launching opens AG ONE SAFE. The Admin connects the Entra tenant through the
  connector and consents to a permission set built only from the controls the tier includes.
- **Assess** — the control library is already in the platform, by category and by execution type. The
  Admin runs the assessment; every control in scope for the tier is checked, read-only.
- **See what failed, and why** — pass or fail per control, with the reason in plain English, the
  evidence the tenant returned, and the action that would close it.
- **Remediate** — advisory (AI-written guidance, nothing changed) or agentic (AI plan, Approver
  signature, applied with a rollback point held).
- **Report** — posture by tier and category, pass/fail per control with the reason, what was
  remediated and by whom, and the CIS to NIST mapping behind it.

## 2.2 How it works

![High-level design — the marketplace, the separate SAFE deployment, the in-house AI, and the shared tier-aware database](../diagrams/exports/01-how-it-works-hld.png){width=6.4in}

Two deployments, one journey.

| Piece | What it is for |
|---|---|
| AG ONE Marketplace | Lists AG ONE SAFE and its three tiers. The purchase creates the tenant, records the tier entitlement, and puts the product in the customer's dashboard. Launching hands off to the SAFE app service with the tenant, the tier and the user's role. |
| AG ONE SAFE (separate app service) | The product: onboarding and consent, control scope, assessment, results, remediation, reporting. Multi-tenant, one deployment for every customer. |
| Control library | 117 CIS-aligned controls, NIST-mapped, grouped by category, each bound to an execution type. Global: one copy, every tenant. |
| Assessment engine | Runs each control's own check by its type and applies that control's own pass/fail rules. Control-agnostic. |
| Remediation orchestrator | Advisory: asks the AI for guidance, writes nothing. Agentic: takes the AI's plan, enforces the gates, captures the rollback point, applies the change, re-assesses, and rolls back on request. |
| Connectors | PowerShell (Exchange Online, Teams, SharePoint, out of process), Graph API, MCP tool calls, plus Azure Resource Manager and partner APIs on the same contract. |
| In-house AI | Writes the advisory and plans the agentic change. Never executes anything, never holds a credential. |
| SAFE database | One database, all tiers: library, tenants and entitlements, assessments and results, advisories, agentic tasks and approvals, rollback points, audit chain, reports. Segregated by tenant, scoped by tier. |
| Reporting | Built from the assessment results and the audit chain, never from a second copy of the truth. |

## 2.3 Why it can be trusted with a live tenant

- Assessment reads. Advisory writes nothing at all. The only write is an approved agentic change.
- Every agentic change is planned, previewed with what it will touch, signed by a named Approver who
  is not the requester, and only then applied.
- The settings a fix will change are captured and fingerprinted first, so there is always a way back;
  a rollback is refused if something else has moved them since.
- A control needing a licence the customer does not own can never execute, approved or not.
- Every step — consent, assessment, advice, approval, change, rollback, report — is sealed into an
  append-only hash-chained trail that cannot be edited afterwards.

---

# 3. Low Level Diagram

![End-to-end low-level architecture — nine layers, every type named, with the methods, options and columns that do the work](../diagrams/exports/03-end-to-end.png){width=6.4in}

Open `diagrams/ag-one-safe-end-to-end.drawio` (page 03) to read it at full size. The layers are:

| Layer | Responsibility | Principal types |
|---|---|---|
| Users, roles and client | Browser, the AG ONE launch hand-off, role gates | roles `Admin`, `Approver` |
| Web / API | HTTP surface, role gates, DTO validation | `TenantsController`, `ControlsController`, `AssessmentsController`, `ResultsController`, `RemediationController`, `ApprovalsController`, `ReportsController`, `AuditController` |
| Hosted workers | Long-running work off the request thread | `ScanWorker`, `MaintenanceWindowWorker`, `IScanQueue` (`Channel<ScanRequest>`) |
| Application — orchestration and policy | Assessment and remediation orchestration, entitlement, AI agent, gates | `AssessmentService`, `TierEntitlementService`, `RemediationService`, `AiRemediationAgent`, `AdvisoryService`, `BlastRadiusAnalyzer`, `ApprovalService`, `SnapshotService`, `ParameterRenderer`, `PayloadSanitizer`, `LicenceGate`, `AgentPolicyOptions` |
| Application — evaluation, scoring, audit | Raw JSON to a verdict, scoring, sealing the record | `AssertionEvaluator`, `JsonPathResolver`, `OperatorRegistry`, `FailureMessageFormatter`, `PostureScoreCalculator`, `AuditLogService`, `ReportBuilder` |
| Infrastructure | Persistence, library loading, AI client, secrets, tokens, health | `AgOneSafeDbContext`, `ControlLibraryLoader`, `WorkbookImporter`, `AiClient`, `SubscriptionSink`, `KeyVaultSecretProvider`, `ClientCredentialsTokenProvider`, `ConnectorHealthProbe`, `PurviewAuditMirror` |
| Persistence and secret stores | SAFE database, Key Vault, library packs, emulator seed | SQL Server (SQLite for local), Azure Key Vault, `App_Data/catalog/*.json` |
| Executors (control types) | The only code that touches a customer tenant | `IControlExecutor`: `PowerShellExecutor`, `MicrosoftGraphExecutor`, `McpExecutor`, `AzureRestExecutor`, `AzureResourceGraphExecutor`, `ManualExecutor` |
| Customer tenant and external systems | Everything outside the platform | Entra ID, Exchange Online / Teams / SharePoint, Azure via delegation, MCP servers, the in-house AI service, Purview, Pax8 |

**Project structure and dependency direction.** `AgOneSafe.Domain` holds entities and enums.
`AgOneSafe.Application` holds orchestration, entitlement, agent policy, assertion evaluation, DTOs
and interfaces, and depends only on Domain. `AgOneSafe.Infrastructure` implements those interfaces —
EF Core, the executors including MCP, the AI client, the tenant emulator, the library loader, Key
Vault and the hosted workers. `AgOneSafe.Web` composes them. Application declares
`IAgOneSafeDbContext`, `IControlExecutor`, `IRemediationAgent` and `IAiClient`; Infrastructure
implements them, which is what keeps the orchestration testable without a database server, a
customer tenant or the AI service.

**The other low-level pages** in the same file: assessment flow (04), remediation advisory and
agentic with every gate (05), control types and simulation mode (06), type map with method
signatures (07), data model (08), control library authoring (09), roles, consent and the audit chain
(10).

---

# 4. Technical Flow Diagram and Details

![One pass through the flow — from the AG ONE Marketplace to a downloaded report](../diagrams/exports/02-flow-marketplace-to-report.png){width=6.4in}

Steps 1 to 16 and 22 to 23 are the same for every customer. Step 17 forks: **advisory** changes
nothing and is available from Tier 2; **agentic** is Tier 3 and reaches the tenant only after an
Approver signs it. **The only write to a customer tenant in the whole flow is step 21.**

## 4.1 Subscribe and provision — steps 1 to 3

- **1. Choose the product and tier.** The customer selects AG ONE SAFE in the AG ONE Marketplace and
  picks Tier 1, 2 or 3.
- **2. Subscribe.** The purchase creates the customer as a new tenant, records the tier entitlement
  and the subscription state, and lists the product in their dashboard.
- **3. Provision in SAFE.** `SubscriptionSink.ApplyAsync(SubscriptionEvent)` creates the
  `TenantConnection`, stores the `Subscription` with its `TierId`, and derives the capability set.
  Global settings (library, categories, tiers, framework mappings) are shared; tenant settings are
  created empty, ready for onboarding. Audit: `TenantProvisioned`.

Subscription changes are events, not a nightly copy: an upgrade from Tier 2 to Tier 3 takes effect on
the next capability check, and a suspension blocks new assessments without deleting anything.

## 4.2 Launch — steps 4 and 5

- **4. Launch the product** from the AG ONE dashboard.
- **5. Hand off to the SAFE deployment.** AG ONE passes the signed-in identity, the tenant and the
  tier to the SAFE app service, which is a separate deployment. The user arrives as `Admin` or
  `Approver`; there are no other roles. The hand-off is a signed, short-lived token, and SAFE
  re-resolves the tenant and tier from its own database rather than trusting the values in the token
  for anything but identification. Audit: `ProductLaunched`.

## 4.3 Connect and consent — steps 6 to 9

- **6. Start the connector.** `TenantsController.StartConnector(tenantId, workloads[])`. The Admin
  chooses the workloads in scope for the tier.
- **7. Build the consent request.** The permission set is assembled from the `RequiredScopes` of the
  actions on the controls **in the tier's scope, minus the tenant's exclusions** — nothing wider. SAFE
  generates the consent URL, the PowerShell app-only setup and the Azure delegated-role definition.
- **8. Admin consents.** The customer's Global Administrator approves the permission set for the SAFE
  application; Azure subscriptions are delegated for the Azure controls; MCP servers are registered
  per tenant with their own credential. The callback records who consented and when.
- **9. Verify the connection.** `ConnectorHealthProbe.ProbeAsync(tenant, connector)` runs a
  reachability and consent probe per connector (Graph, Exchange Online, Teams, SharePoint, Azure, MCP)
  using `IControlExecutor.IsAvailableAsync`. The credential reference is stored in Key Vault. Anything
  amber shows as one connector problem rather than 117 failed controls. Audit: `ConsentGranted`,
  `ConnectorsVerified`.

## 4.4 Control scope — steps 10 and 11

- **10. Load the predefined controls.** The library is already in the SAFE database, so no authoring
  happens at onboarding. `TierEntitlementService.ScopeFor(tenant)` selects controls where
  `MinimumTier <= tenant.Tier`, presented by **category**, each carrying its **execution type**.
- **11. Confirm the scope.** The Admin can exclude a category or an individual control, which narrows
  both the assessment and the next consent request. The resolved scope is stored with each assessment,
  so an old run still explains itself after a tier change or an exclusion change. Audit:
  `ScopeConfirmed`.

## 4.5 Assess — steps 12 to 14

- **12. Run the assessment.** `AssessmentsController.Run(tenantId)` validates, enqueues a
  `ScanRequest` and returns `302`; the page polls `GET /Assessments/Status/{id}`. Tier 2 and above can
  also schedule it.
- **13. Execute every control in scope.** `ScanWorker` calls `AssessmentService.RunAsync`, which loads
  the scope, creates the `Assessment`, appends `AssessmentStarted`, and fans out with
  `Parallel.ForEachAsync` at `ScanOptions.MaxConcurrency` (default 8). Each control is dispatched by
  its type:

| Execution type | How it runs | Notes |
|---|---|---|
| `PowerShell` | Rendered script written to a scratch file and run by `pwsh -NoProfile -NonInteractive -File` in a child process | Secret injected as an environment variable on the child, hard timeout kills the process tree, transcript scanned backwards for the trailing JSON, scratch file deleted in a `finally` |
| `GraphApi` | Request descriptor `{ method, path, select, body }` over HTTPS with an app-only token | `GET`/`HEAD` are reads; anything else is a write and is refused unless the task is approved |
| `Mcp` | `{ server, tool, arguments }` — connect to the named MCP server, discover its tools, call the named tool | Arguments outside the tool's schema are refused, and only the tool the control names may be called |
| `AzureRest` / `AzureResourceGraph` | Descriptor over HTTPS through the Azure delegation | KQL for tenant-wide inventory checks |
| `Manual` | Returns `Manual` with the verbatim instruction | Keeps the control visible instead of silently passing it |

- **14. Configuration returned.** Whatever the control asked for, as JSON — the evidence behind the
  verdict. This phase is read-only.

## 4.6 Results — steps 15 and 16

- **15. Verdict, reason and evidence.** `AssertionEvaluator.Evaluate(json, rules, logic)` resolves
  each rule's path, applies its operator, and renders its failure message. `ControlResult` rows are
  immutable evidence; failures are promoted into `Finding` rows that persist across assessments.
- **16. Review the results.** Posture by category and by framework, failures ranked by risk, and the
  evidence behind each one.

**Outcomes**

| Outcome | Meaning | Effect on score |
|---|---|---|
| `Pass` | Assertions satisfied | Numerator and denominator |
| `Fail` | At least one assertion failed | Denominator only; raises or refreshes a finding |
| `Error` | Connector failed, or output was not JSON | Excluded; reported separately |
| `Manual` | Manual type, or no assertions configured | Excluded; stays in the roadmap |
| `Skipped` | Above the tenant's tier, or excluded from scope | Excluded, with an explicit reason |

**Scoring** is severity-weighted, not a control count:

```text
weight(control) = RiskWeight (1-10) × Severity (Low 1 … Critical 4)
posture         = 100 × Σ weight(passed) / Σ weight(passed + failed)
```

Errored and manual controls are excluded from both sides and surfaced separately: an unreachable
control is not evidence of a failure, and must not be counted as a pass either. Skipped controls are
the tier-upgrade conversation, stated as fact rather than as a sales line.

**Assertion contract.** Paths are deliberately smaller than JSONPath: the document root, a
case-insensitive property, a nested walk, an array index, and one wildcard projection
(`value[*].properties.httpsOnly`). Operators cover equality, projections (`AllEqual` / `AnyEqual`),
truthiness, containment, numeric comparison, `Between`, emptiness, `Regex` with a timeout, the
`Count*` family and `Exists` / `NotExists`. **A missing path fails every value comparison** — silently
passing because the tenant did not return the expected property is the worst possible failure mode for
a compliance product. Failure messages take `{actual}`, `{expected}`, `{secondary}`, `{path}` and
`{count}`, and the rule's hint becomes the required action.

**Findings outlive assessments.** A control that starts passing closes its finding as `Verified`; a
control that regresses reopens the same finding rather than creating a duplicate, which is what makes
the trend in the report meaningful.

## 4.7 Remediation — steps 17 to 21

![Remediation — advisory and agentic, with every gate](../diagrams/exports/05-remediation-advisory-agentic.png){width=6.4in}

- **17. Choose how to fix it.** `RemediationController.Request(findingId, RemediationMode)`, Admin
  only. `TierEntitlementService.Allows` checks the tier: Tier 1 refuses both modes (as an upgrade
  prompt, not an error), Tier 2 allows advisory, Tier 3 allows both. Either mode builds the same AI
  context: the control's metadata and verbatim wording, its framework mappings, the failure reason,
  the required action, the evidence, the control's own remediation payload if it has one, and the
  licences the tenant owns. **No secrets, tokens or personal data go into a prompt.**
- **18. The AI produces the remediation.** `IAiClient.CompleteAsync(prompt, schema, ct)` calls the
  in-house AI service; the response is validated against a schema and rejected if it does not match,
  so the model cannot introduce a free-form command. Prompt, response, model version and latency are
  stored with the task.
  - **Advisory** — `AdvisoryService.CreateAsync` produces `Advisory { Summary, Impact, Steps[],
    Script?, ExpectedResult, References[] }`. The script is rendered from the control's own payload
    where one exists, shown as copyable text, and marked *not executed by AG ONE SAFE*. The finding
    stays `Open`; the Admin can mark the advisory `Accepted`, `Deferred` (with a reason and a date) or
    `RiskAccepted`. The next assessment is what closes it.
  - **Agentic** — `AiRemediationAgent.PlanAsync` produces a `RemediationPlan`: the rendered command,
    the blast radius (which objects, their current and proposed values), the derived impact tier,
    whether it is reversible, and how many signatures it needs. `ValidatePlan` then requires the
    rendered command to match the catalog payload for that control with only its declared `{{tokens}}`
    substituted, the parameters to pass the runtime allow-list, and a rollback action to exist or the
    plan to be marked non-reversible. A plan that fails validation is discarded, not shown.
    `DryRunAsync` rehearses it: `-WhatIf` where published, otherwise the rendered payload as a
    preview; write methods and state-changing tool calls are refused while `DryRun` is true.
- **19. Approve the agentic change.** `ApprovalsController.Decide`, Approver only. The Approver sees
  the plan, the objects it will touch and the exact command. Two distinct approvers are required for a
  critical or destructive change; the requesting Admin is refused as approver; rejecting returns the
  task to step 17, where advisory remains available.
- **20. Apply it, then prove it.** `RemediationService.ExecuteAsync` re-checks every gate at the moment
  of writing, captures the rollback point (`SnapshotService.CaptureAsync` — the settings re-read *now*,
  stored with a SHA-256 of the canonical payload), executes the signed payload through the same
  connector the control's type names, and then calls
  `AssessmentService.RunForControlAsync` for a verification re-assessment.
- **21. The change is applied, then re-read.** The tenant's own answer on the re-read is what marks the
  control fixed. A rollback replays the captured settings through the same connector and is **refused**
  if the fingerprint no longer matches, because restoring a stale value would be a second unplanned
  change.

**The gate chain.** Gates 0 to 5 decide whether and by whom a change may be signed; gates 6 to 11
decide whether the write may happen at all and cannot be signed away.

| # | Gate | Rule |
|---|---|---|
| 0 | Entitlement | The tenant's tier must allow the mode; agentic is Tier 3 only, re-checked at execution |
| 1 | First remediation | The first agentic fix on any tenant always stops at the human gate |
| 2 | Severity threshold | Medium and above requires a signature |
| 3 | Multi-signature | Critical impact or a destructive action requires two **distinct** approvers |
| 4 | Separation of duties | The Admin who requested it cannot approve it; `(RequestId, ApproverId)` is unique |
| 5 | Large blast radius | Above 250 impacted objects a second approver is added automatically |
| 6 | Licence gate | A control needing an unowned SKU can never execute; it becomes a Pax8 quote |
| 7 | Rehearsal | Writes and state-changing tool calls are refused while `DryRun` is true |
| 8 | Snapshot integrity | Rollback refuses a state whose hash no longer matches |
| 9 | Timeout and isolation | Every payload runs in a child process with a hard kill; one failed task never aborts a wave |
| 10 | Maintenance window | Batch waves execute only inside the tenant's window |
| 11 | AI containment | The AI never executes, never holds a credential, and cannot widen a payload beyond the catalog shape |

## 4.8 Report — steps 22 and 23

- **22. Ask for the report and download it.** `ReportsController.Generate(tenantId, from, to,
  category?)` then `Download(reportId)`.
- **23. Built from the record.** `ReportBuilder.BuildAsync` assembles posture by tier, category and
  framework; pass/fail per control with its reason and evidence; what was advised, changed, verified or
  rolled back and by whom; and the CIS and NIST mapping behind every line. Returned as PDF or
  spreadsheet with a machine-readable evidence pack alongside it. It is built from the assessment
  results and the audit chain — never from a second copy of the truth.

## 4.9 Executor contract and simulation

```csharp
public interface IControlExecutor
{
    ControlType ControlType { get; }
    Task<bool> IsAvailableAsync(CancellationToken ct = default);
    Task<ExecutionResult> ExecuteAsync(ExecutionRequest request);
}
```

`ExecutionRequest` carries the tenant connection, the control action, the rendered payload, the
parameters, the execution mode, the dry-run flag, the timeout, the module or MCP server, and the
required scopes. `ExecutionResult` carries success, the JSON the assertions run against, the transcript
the auditor reads, the duration, the exit code and any error.

Every executor honours `TenantConnection.ExecutionMode`. In `Simulation`, the same library payloads run
against a deterministic per-tenant JSON state document; for PowerShell, `AgTenantEmulator.psm1`
installs a `CommandNotFoundAction` handler so read verbs return the stored object and write verbs merge
their parameters back into it. Because the state is genuinely mutated, the whole loop runs with no
customer tenant: the assessment fails, the fix changes the state, the verification passes, and the
rollback restores. That is what makes the demo and the CI test the same thing.

---

# 5. DB Changes

One SAFE database serves every tenant and all three tiers. **Global** tables hold the shared control
library; **tenant-owned** tables carry `TenantConnectionId` and are filtered by a global query filter so
a query cannot cross tenants.

## 5.1 New: marketplace, tier and entitlement

| Table | Columns of note |
|---|---|
| `Subscriptions` | `Id` (PK); `MarketplaceSubscriptionRef` (**unique** — from AG ONE); `TenantConnectionId` (FK); `ProductCode`; `TierId` (FK); `Status` (`Active`/`Suspended`/`Cancelled`); `PurchasedBy`; `PurchasedAt`; `RenewsAt`. Written by the hand-off from AG ONE; SAFE never bills, it only reads the entitlement |
| `Tiers` | `Id` (`Tier1`/`Tier2`/`Tier3`); `Name`; `Description`; `DisplayOrder` |
| `TierCapabilities` | `TierId` (FK); `Capability` (`Assess`/`Schedule`/`Advisory`/`Agentic`/`Report`/`Export`/`ApiAccess`); `Limits` (assessments per month, retention). One row per capability per tier, so moving a capability between tiers is data |
| `TenantScopeExclusions` | `TenantConnectionId` (FK); `ControlDefinitionId` or `ControlCategoryId`; `ExcludedBy`; `ExcludedAt`; `Reason` |

## 5.2 Changed: the control library becomes categorised, typed and tiered

| Table | Change |
|---|---|
| `ControlDefinitions` | Upsert key becomes **unique `(Framework, ControlReference)`**. New columns: `ControlCategoryId` (FK), `ExecutionType` (`PowerShell`/`GraphApi`/`Mcp`/`AzureRest`/`Manual`), `MinimumTier`. Existing columns retained: title, description, rationale, severity, verbatim audit and remediation text, user impact, required licence, risk and effort weights, enabled |
| `ControlCategories` | **New.** `Id`; `Name`; `Description`; `DisplayOrder` — Identity and access, Email and collaboration, Data protection, Device, Azure platform, Logging and monitoring |
| `ControlFrameworkMappings` | **New.** `ControlDefinitionId` (FK); `Framework` (`CIS`/`NIST_CSF_2`/future); `Function`; `Category`; `Reference`; `Notes`; **unique `(ControlDefinitionId, Framework, Reference)`**. Many-to-many, so an expanded NIST mapping — or a new framework entirely — is an insert, not a migration |
| `ControlActions` | `Executor` renamed to the control's `ExecutionType` semantics; `Module` now also carries the MCP server name; payload may be a script, an HTTP descriptor or `{ server, tool, arguments }` |

## 5.3 Changed: remediation gains a mode, and advisory gains a table

| Table | Change |
|---|---|
| `RemediationTasks` | New `Mode` (`Advisory`/`Agentic`), `AiModelVersion`, `AiPromptId`. Existing: status, impact tier, rendered script, blast radius, reversible, requires approval, required signatures, estimated seconds, snapshot FK, batch FK |
| `Advisories` | **New.** `Id`; `FindingId` (FK); `RemediationTaskId` (FK, nullable); `Summary`; `Impact`; `ExpectedResult`; `StepsJson`; `Script` (rendered, copyable, never executed); `ReferencesJson`; `AiModelVersion`; `AiPromptId`; `GeneratedAt`; `Acceptance` (`Pending`/`Accepted`/`Deferred`/`RiskAccepted`); `AcceptedBy`; `AcceptedAt`; `DeferredUntil` |
| `ApprovalSignatures` | Unchanged shape, tightened rule: the signer must hold the Approver role and must not be the Admin who requested the task |
| `Reports` | **New.** `Id`; `TenantConnectionId` (FK); `Kind` (`Posture`/`Framework`/`Evidence`/`Executive`); `FromUtc`; `ToUtc`; `CategoryFilter`; `Format`; `Status` (`Queued`/`Building`/`Ready`/`Failed`); `BlobUri`; `Sha256`; `GeneratedBy`; `GeneratedAt`; `ExpiresAt` |

## 5.4 Unchanged: the tables that already worked

`TenantConnections` (plus `Tier` and the exclusion links), `ConnectorHealthChecks`, `Assessments`
(plus the resolved scope), `ControlResults` (plus `CategoryId` for grouping), `Findings`,
`RemediationExecutions`, `RemediationBatches`, `ApprovalRequests`, `ConfigurationSnapshots`,
`ServiceEscalations`, `AuditLogEntries`.

![Data model — the shared library, the tenant data, and the tier entitlement](../diagrams/exports/08-data-model.png){width=6.4in}

## 5.5 Constraints and indexes that carry a rule

- **Unique `(Framework, ControlReference)`** on `ControlDefinitions` — makes the library loader
  idempotent and safe to re-run after a revision without losing findings history.
- **Unique `(ControlDefinitionId, Framework, Reference)`** on `ControlFrameworkMappings` — lets NIST
  mappings expand without duplicating.
- **Unique `MarketplaceSubscriptionRef`** on `Subscriptions` — a replayed marketplace event cannot
  create a second tenant.
- **Unique `(ApprovalRequestId, ApproverId)`** on `ApprovalSignatures` — "two distinct approvers" is a
  database constraint.
- **Unique `Sequence`** on `AuditLogEntries`, with no update or delete mapping — breaking the chain
  requires database-level access, and the Purview mirror still disagrees.
- Supporting indexes: `ControlResults (AssessmentId, ControlDefinitionId)`,
  `ControlDefinitions (ControlCategoryId, MinimumTier)`, `Findings (TenantConnectionId, Status)`,
  `RemediationTasks (FindingId, Mode, Status)`, `Advisories (FindingId, Acceptance)`,
  `Reports (TenantConnectionId, Status)`.

## 5.6 Segregation, migration and rollout

- **Tenant segregation** — every tenant-owned table carries `TenantConnectionId` and the `DbContext`
  applies a global query filter on it. The library, categories, tiers and framework mappings are
  global: one copy, reused by every customer, which is what makes 117 controls maintainable.
- **Tier segregation** — scope is the intersection of the tier's controls and the tenant's exclusions,
  resolved once per assessment and stored with it. Capability checks are enforced in the application
  and re-checked at execution.
- EF Core migrations, one per delivery stage. SQLite for local and CI (note it cannot sort
  `DateTimeOffset`, which is why queries order by the monotonic key); `UseSqlServer` for shared
  environments.
- Reference data is loaded, not migrated: `ControlLibraryLoader.LoadPacksAsync` upserts the packs and
  their framework mappings on start-up or on demand.
- **A new control, category, framework mapping, provider or tier capability needs no schema change.**
- Retention: `ControlResults`, `RemediationExecutions` and `Advisories` carry the bulk of the data.
  Agree a retention window per tier, archive rather than delete, and never break the continuity of
  `AuditLogEntries` — `VerifyChainAsync` must still pass.

---

# 6. Resource Management Based on PRD

## 6.1 Platform resources, traced to the requirement that drives them

| Resource | Driven by | Notes |
|---|---|---|
| App Service / Container App for **AG ONE SAFE** | "a separate app service deployment, launched from AG ONE" | PowerShell controls spawn child `pwsh` processes, so size for CPU and process headroom; the image must carry `pwsh` and the workload modules |
| Integration with the existing **AG ONE Marketplace** | Subscription, tier entitlement and product launch | Subscription events plus a signed launch hand-off; no billing logic in SAFE |
| Azure SQL Database (**one SAFE database**) | "Tier 1, 2 and 3 supported within a single SAFE database" | Global library plus tenant-segregated data; growth driven by results, executions and advisories, not by control count |
| Azure Key Vault | Credential handling | One credential per customer tenant; the database holds a reference only |
| Entra ID app registration (multi-tenant) | Connector and admin-consent flow | Consent list generated from the controls in the tenant's tier scope |
| Azure Lighthouse delegation | Azure controls | Purpose-built role covering only the resource types the Azure controls touch |
| **In-house AI service** capacity | Advisory (P1) and agentic planning (P2) | Sized per remediation request, not per assessment; responses are schema-validated and cached per (control, evidence hash) to keep cost proportional to distinct failures |
| MCP server endpoints | `Mcp` control type and future providers | Registered per tenant where they need tenant credentials |
| Blob storage | Report and evidence downloads | Reports are generated artefacts with a hash and an expiry |
| Application Insights / Log Analytics | Assessment duration, connector failures, gate decisions, AI latency | Needed to evidence the performance and governance requirements |
| Microsoft Purview (customer tenant) | Immutable audit requirement | Receives a mirror of every audit entry |
| Pax8 connector | Licence gaps become quotes | The commercial path out of a blocked control |
| Environments | Safe change | Local (SQLite + Simulation), CI (SQLite in memory + real `pwsh` + stubbed AI), Demo (Simulation only, no customer data), Pilot and Production (SQL Server, Live) |

## 6.2 People and skills, mapped to the work

| Role | Responsibility | Where it is needed |
|---|---|---|
| Solution architect / tech lead | Guards the "controls are data" boundary, the tier model and the gate chain; owns the interfaces | All stages; decisive in Stages 0-1 and 4-5 |
| .NET engineers | Domain, application services, EF Core, executors including MCP, workers, UI | Stages 0-6 |
| **Control authors** (security / M365 engineers) | The 117 controls: check payload, assertion rules, remediation and rollback payloads, category, type, tier, emulator fixture | Stages 1-3 and 7, continuously afterwards |
| AI engineer | Prompt and response schema design, grounding on control evidence, plan validation, evaluation harness, cost and latency control | Stages 4-5 and 8 |
| Azure platform engineer | App registration, consent flow, Lighthouse role, Key Vault, environments, deployment, marketplace integration | Stages 2, 6 and 9 |
| QA / automation | Operator table tests, gate tests, tier-entitlement tests, the full-loop simulation test, per-control acceptance | Stages 3-5 and 7 |
| Compliance / GRC lead | CIS wording, NIST mappings, evidence format, approval policy, report content | Stages 1, 5 and 8 |
| Delivery manager | Sequencing, onboarding runbook, ownership model, resource allocation | All stages; owns the onboarding definition in Stage 2 |
| Support / operations | Onboarding execution, connector health, escalations, chain verification, report requests | Stage 9 onward |

**Two capacity truths worth stating plainly.**

- **Customer onboarding is currently manual.** It needs a documented runbook, a named owner per step
  (marketplace subscription, connector, consent chase, connector verification, scope confirmation,
  first assessment), and enough people to run several onboardings in parallel. The requirement sizes
  the definition-and-first-execution work at **one sprint**; the runbook is what makes the second and
  third onboarding cheaper than the first, and it is also the specification for automating it later.
- **The control library is the recurring cost, not the engine.** 117 controls each need verification
  and documentation review, and a control only returns a verdict once an engineer has written its
  rules. Plan control-authoring capacity per category, and treat "controls waiting on assertion rules"
  as a tracked backlog with a burn-down.

## 6.3 Runtime resource controls already in the design

- `ScanOptions.MaxConcurrency` (default 8) bounds assessment fan-out; per-control timeouts bound each
  call; assessments are queued per tenant so a large customer cannot starve a small one.
- `AgentPolicyOptions.MaxConcurrentRemediations` and `DefaultActionTimeoutSeconds` bound the write
  path; `EstimatedSeconds` feeds maintenance-window planning so a wave that will not fit is not
  started.
- `TierCapabilities.Limits` bounds assessments per month and retention per tier — the commercial model
  and the resource model are the same numbers.
- AI calls are made per remediation request, schema-validated, and cached per (control, evidence hash);
  tokens are cached per (tenant, resource) and secrets per request scope.
- Executors run out of process with a hard kill, so a runaway payload cannot consume the web
  application.

---

# 7. End to End Delivery Plan with Bullets

Stages are sequenced by dependency. Each has an explicit exit criterion, because "done" for this
product is demonstrable behaviour rather than code volume.

- **Stage 0 — Foundations**
  - Solution skeleton with the four projects and the inward dependency direction enforced.
  - Domain entities and enums including `Tier`, `Capability`, `ControlType` and `RemediationMode`.
  - EF Core with SQLite, first migration, CI running unit tests.
  - *Exit:* the solution builds, migrations apply, CI is green.

- **Stage 1 — Control framework and the shared library**
  - Library tables: definitions, categories, actions, assertion rules, framework mappings, tier
    availability.
  - `ControlLibraryLoader` with idempotent upsert on `(Framework, ControlReference)`;
    `AssertionEvaluator`, `JsonPathResolver`, `OperatorRegistry`, `FailureMessageFormatter`.
  - Authoring format under `App_Data/catalog/`, reviewable in a pull request; the first slice of the
    117 authored as a vertical proof (one category, all three execution types).
  - *Exit:* a control expressed only as data produces a pass, a fail with a written reason, and a
    `Manual` outcome when it has no rules, with table tests per operator.

- **Stage 2 — Marketplace, tenancy and onboarding (the "1 sprint" definition work)**
  - Subscription hand-off from AG ONE: tenant provisioning, tier entitlement, signed launch token,
    role mapping to `Admin` / `Approver`.
  - `TierEntitlementService`: capability checks and scope resolution; tenant scope exclusions.
  - Connector and consent flow: permission set generated from the tier's controls, consent callback,
    `ConnectorHealthProbe` per connector, Key Vault credential reference.
  - **Onboarding runbook, ownership model and resource plan written and executed once end to end**,
    covering both global-level and tenant-level configuration.
  - *Exit:* a customer can be taken from marketplace purchase to "all connectors healthy, scope
    confirmed" by following the runbook, and a second onboarding runs in parallel without contention.

- **Stage 3 — Assessment and results (Tier 1 complete)**
  - `PowerShellExecutor`, `MicrosoftGraphExecutor`, `McpExecutor`, executor resolution by
    `ControlType`.
  - `AssessmentService` with bounded concurrency, immutable results, finding upsert,
    `PostureScoreCalculator`; `ScanWorker` and `IScanQueue`.
  - Results UI by category and framework, evidence per control; report generation and download.
  - Simulation mode: tenant emulator, seed merge, deterministic state.
  - *Exit:* Tier 1 is sellable — a tenant is assessed against its scope, every control shows its
    outcome, reason and the exact command that ran, and the customer can download a report. The full
    read path also runs in CI with no tenant.

- **Stage 4 — Advisory remediation (Tier 2, Priority 1)**
  - `IAiClient` and the in-house AI integration: prompt construction grounded on the control and its
    evidence, response schema, validation and rejection path.
  - `AdvisoryService`, `Advisories` table, acceptance states, advisory surfaced on screen, in gap
    analysis and in the report.
  - Scheduled re-assessment; AI evaluation harness (does the advice match the control's own
    remediation guidance?) and cost/latency budgets.
  - *Exit:* every failed control in the shipped library produces actionable guidance a customer
    engineer can follow, with the model version and prompt id recorded so any advisory can be
    reproduced or challenged. **No write path exists yet.**

- **Stage 5 — Agentic remediation with human in the loop (Tier 3, Priority 2)**
  - `AiRemediationAgent.PlanAsync` with `ValidatePlan`; `BlastRadiusAnalyzer`; `ParameterRenderer` and
    `PayloadSanitizer`; dry run per control type.
  - `ApprovalService` with multi-signature, separation of duties and expiry; approval queue and
    signature history for the Approver role.
  - `SnapshotService` capture and hash verification; execute; verification re-assessment; rollback.
  - The full gate chain (0-11) with a test per gate proving the write is refused.
  - `MaintenanceWindowWorker` and batch waves with per-task isolation.
  - *Exit:* a real control is advised, planned, rehearsed, signed, executed, verified and rolled back —
    and the verification re-assessment, not the agent, is what flips it to `Verified`. Every gate has a
    test.

- **Stage 6 — Production readiness**
  - `Azure.Identity`-backed token provider for Live mode; `UseSqlServer`; environment configuration and
    deployment pipeline; `PurviewAuditMirror`.
  - Audit chain verification exposed in the UI; per-tenant query-filter tests; subscription
    suspend/upgrade/downgrade behaviour.
  - *Exit:* a real customer tenant runs Live end to end within the agreed assessment window, and a
    tier change takes effect without a deployment.

- **Stage 7 — Complete the 117 and prove the framework**
  - Author the remaining controls by category, each with its assertion rules, remediation and rollback
    payloads, emulator fixture, and NIST mappings.
  - `WorkbookImporter` for customer inventory; import report listing controls awaiting rules.
  - Per-control acceptance: verification **and** rollback observed for every remediable control.
  - *Exit:* all 117 controls assess, the NIST coverage view is complete, and the "awaiting rules"
    backlog is empty or explicitly deferred with a reason.

- **Stage 8 — Reporting, commercial loop and extensibility proof**
  - Posture history, framework coverage, executive summary, evidence pack, scheduled report delivery.
  - Pax8 escalation wired so a licence gap becomes a quote.
  - Add one new provider through MCP with no platform code change, as the extensibility proof.
  - *Exit:* an auditor can be handed evidence without an engineer preparing it, and a new provider has
    been added as data.

- **Stage 9 — Hardening, pilot and go-live**
  - Performance against the assessment window; failure injection on connectors, timeouts, partial
    waves and AI unavailability (advisory degrades to the control's own guidance rather than failing).
  - Security review of secret handling, parameter sanitisation, role gates, the launch token and the
    AI boundary.
  - Runbooks: onboarding, connector health, chain verification, rollback, escalation; support handover.
  - Pilot customer per tier, then widen.
  - *Exit:* one customer live on each tier, with the rollback path exercised in anger at least once.

**Cross-cutting, every stage**

- A control is not done until its verification and its rollback have both been observed.
- Every new control type arrives with a Simulation branch and a test, or it cannot be demonstrated in
  CI.
- Every gate change arrives with a test that proves a write is refused.
- Every AI change arrives with an evaluation run over a fixed set of failed controls, so a prompt
  change cannot quietly degrade advice.
- The audit chain is verified in CI, so a schema or serialisation change that breaks it fails the build
  rather than the audit.
