---
title: "AG ONE Safe — Design Document"
subtitle: "Introduction · High Level Diagram · Low Level Diagram · Technical Flow · DB Changes · Resource Management · Delivery Plan"
---

# 1. Introduction

Traditional GRC tooling stops at a report. AG ONE Safe closes the loop: it measures a
customer's Microsoft 365 and Azure tenant against the CIS Benchmarks, turns the gaps into a
prioritised roadmap, plans the fix, has a named human approve it, applies it inside the
tenant, and then proves it worked with a second scan — taking a rollback point before every
change.

The loop is:

> tenant onboarding → CIS baseline scan → gap analysis and roadmap → agent plan and blast
> radius → human approval → in-tenant execution → verification re-scan → rollback if needed

Every step writes to an append-only, hash-chained audit log, so the compliance evidence is a
by-product of doing the work rather than a separate exercise.

**The one architectural decision that matters is that controls are data, not code.** A control
is a row in SQL that carries its benchmark metadata, the verbatim "Audit by" and "Remediation"
text from the customer's workbook, an executable action bound to a named executor, and the
assertion rules that turn raw output into a pass or fail verdict with a written reason. The
engine has no knowledge of Safe Links, of storage accounts, or of Conditional Access. It knows
how to read a control's action out of SQL, hand it to whichever executor the action names,
apply the control's own assertions to whatever JSON comes back, and record the verdict, the
reason and the required action. Adding the 60th control, or the 600th, is an insert; supporting
a new runtime is one class plus one registration.

**Standards.** CIS Benchmarks for Microsoft 365 and Azure, mapped to NIST CSF v2. Every control
carries its CIS Critical Security Control and its NIST CSF function and category, so one scan
produces both a CIS result and a NIST coverage view.

**Audience.** Technical lead, solution architect, delivery manager, and the security engineers
who author controls.

**What this document contains.**

- the high-level view, for a first conversation or a steering group;
- the low-level view, for whoever builds it;
- the end-to-end technical flow from onboarding to rollback, step by step, with the rules and
  contracts behind each step;
- the database changes the design requires;
- the platform resources and the people needed, traced to the product requirements;
- an end-to-end delivery plan.

**Deliberate MVP boundaries**, stated here so they are not read as omissions: SQLite is the
default database and becomes SQL Server in one line; live token acquisition is not wired up and
the token provider fails with a clear error rather than pretending; the remediation agent is
rules-based and deterministic, and an LLM planner can replace it behind the same interface and
the same gates; Pax8 posts a local quote reference until the connector is configured; and the
shipped catalog is 59 curated controls rather than the customer's full workbook, which the
importer brings in as inventory.

**A note on naming.** Type and member names in this document follow the solution design where it
names them, and are otherwise the natural naming implied by it. Where the code differs, the code
is authoritative.

---

# 2. High Level Diagram

## 2.1 What it does

![Executive view — the loop, what the customer gets, and why it is safe to let it change a live tenant](../diagrams/exports/00-executive-view.png){width=6.4in}

The platform runs a continuous six-stage loop over each customer tenant:

- **Connect** — the tenant is onboarded once, with only the permissions the enabled controls
  actually need.
- **Measure** — every enabled CIS control is checked against the live tenant, read-only, in
  minutes.
- **Prioritise** — gaps come back weighted by risk, each with a plain-English reason and the
  action that closes it.
- **Approve** — the platform proposes the fix and shows exactly what it will touch; a named human
  signs it, and two distinct people sign a critical or destructive change.
- **Fix** — the change is applied inside the tenant, in the maintenance window, after the current
  settings have been captured as a way back.
- **Prove and reverse** — the control is re-checked and only then marked fixed; the captured
  settings can be put back on request.

Everything each stage does is recorded in a sealed audit trail, which is also mirrored into the
customer's own immutable log.

## 2.2 How it works

![High-level design — the loop, the platform's pieces, and what it talks to in the customer tenant](../diagrams/exports/01-how-it-works-hld.png){width=6.4in}

| Piece | What it is for |
|---|---|
| Web UI and API | Where a scan is started, a gap is read, a fix is planned and an approval is signed. Role-gated, and it never writes to a customer tenant itself. |
| Control catalog | One row per CIS control: the metadata, the auditor's verbatim wording, the check to run, and the rules that decide pass or fail. |
| Scan engine | Runs each control's own check, applies that control's own rules, records the verdict with a written reason. Control-agnostic. |
| Remediation agent and safety gates | Writes the fix, previews the blast radius, decides how many approvals are needed, takes the rollback point, applies the change, re-scans, and rolls back on request. |
| Connectors (executors) | PowerShell for Exchange Online, Teams and SharePoint; Microsoft Graph; Azure Resource Manager; Azure Resource Graph; partner HTTP APIs; and "manual" for what cannot be automated yet. |
| Background workers | Scans run off the request thread; batched fixes wait for the tenant's maintenance window. |
| Posture, roadmap and evidence | Severity-weighted score, gap analysis, CIS to NIST CSF v2 coverage, and exportable evidence per control. |
| Simulated tenant | The same catalog checks and fixes run against a per-tenant state file whose state really changes, so the loop is demonstrable and testable with no customer tenant. |
| Audit chain | Append-only, hash-chained, verifiable, and mirrored into the customer's own log. |

## 2.3 The properties that make it safe to point at a live tenant

- **Controls are data, not code** — a new benchmark, section or customer-specific control is a
  data change, not a release.
- **Nothing reaches a tenant without a gate** — first fix on a tenant always stops for a human;
  medium and above needs a signature; critical or destructive needs two distinct approvers; a
  wide-reaching change adds another; a missing licence blocks the fix even when approved.
- **Every change is reversible on purpose** — the settings a fix will change are re-read and
  hashed immediately before the change; a rollback replays them and refuses to run if the state
  has drifted since.
- **The evidence is the work** — scan results are written once and never edited, a gap keeps its
  history across re-scans, and every step is sealed into a verifiable hash chain.

---

# 3. Low Level Diagram

![End-to-end low-level architecture — nine layers, every type named, with the methods, options and columns that do the work](../diagrams/exports/03-end-to-end.png){width=6.4in}

The low-level page is a single canvas of nine layers. Open
`diagrams/ag-one-safe-end-to-end.drawio` (page 03) to read it at full size; the layers are:

| Layer | Responsibility | Principal types |
|---|---|---|
| Users, roles and client | Browser, Entra ID sign-in, role gates | roles `Ciso`, `Engineer`, `Auditor` |
| Web / API | HTTP surface, role gates, antiforgery, DTO validation | `TenantsController`, `AssessmentsController`, `FindingsController`, `RemediationController`, `ApprovalsController`, `ReportsController`, `CatalogController`, `AuditController` |
| Hosted workers | Long-running work off the request thread | `ScanWorker`, `MaintenanceWindowWorker`, `IScanQueue` (`Channel<ScanRequest>`) |
| Application — orchestration and policy | Scan and remediation orchestration, agent policy, safety gates | `AssessmentService`, `RemediationService`, `PolicyDrivenRemediationAgent`, `BlastRadiusAnalyzer`, `ApprovalService`, `SnapshotService`, `ParameterRenderer`, `PayloadSanitizer`, `LicenceGate`, `ServiceEscalationService`, `AgentPolicyOptions` |
| Application — evaluation, scoring, audit | Turning raw JSON into a verdict, scoring, sealing the record | `AssertionEvaluator`, `JsonPathResolver`, `OperatorRegistry`, `FailureMessageFormatter`, `PostureScoreCalculator`, `AuditLogService` |
| Infrastructure | Persistence, catalog, secrets, tokens, health, mirroring | `AgOneSafeDbContext`, `CatalogLoader`, `WorkbookImporter`, `KeyVaultSecretProvider`, `ClientCredentialsTokenProvider`, `ConnectorHealthProbe`, `PurviewAuditMirror`, `Pax8McpClient` |
| Persistence and secret stores | SQL, Key Vault, catalog packs, emulator seed, workbook | SQL Server / SQLite, Azure Key Vault, `App_Data/catalog/*.json`, `App_Data/emulator/tenant-seed.json` |
| Executors | The only code that touches a customer tenant | `IControlExecutor` implementations: `PowerShellExecutor`, `MicrosoftGraphExecutor`, `AzureRestExecutor`, `AzureResourceGraphExecutor`, `HttpApiExecutor`, `ManualExecutor` |
| Customer tenant and external systems | Everything outside the platform | Exchange Online / Teams / SharePoint, Microsoft Graph, Azure Resource Manager via Lighthouse, Azure Resource Graph, Entra ID token endpoint, Purview, Pax8 |

**Project structure and dependency direction.** `AgOneSafe.Domain` holds entities and enums with
no behaviour beyond invariants. `AgOneSafe.Application` holds orchestration, agent policy,
assertion evaluation, DTOs and interfaces, and depends only on Domain. `AgOneSafe.Infrastructure`
implements those interfaces — EF Core, executors, the tenant emulator, the catalog loader and
Excel importer, Key Vault, Pax8 and the hosted workers. `AgOneSafe.Web` composes them.
`AgOneSafe.Tests` runs the engine against SQLite in memory and spawns a real `pwsh` for the
PowerShell tests. The direction is inward: Application declares `IAgOneSafeDbContext` and
`IControlExecutor`; Infrastructure implements them. That is what keeps the orchestration testable
without a database server or a customer tenant.

**Further low-level pages** in the same file, for the areas that need more room than one canvas
allows: scan flow (page 04), remediation and safety gates (05), executors and simulation mode
(06), type map with method signatures (07), data model (08), catalog authoring and workbook
import (09), identity, secrets and the audit chain (10).

---

# 4. Technical Flow Diagram and Details

![One pass through the loop — from tenant onboarding to a verified fix, and back out again](../diagrams/exports/02-flow-onboarding-to-rollback.png){width=6.4in}

Steps 1 to 20 run in sequence. Steps 21 to 24 run only if someone asks for the change to be
reversed. **The first write to the customer tenant is step 16** — everything before it either
reads or rehearses.

## 4.1 Onboarding — steps 1 to 4

- **1. Register the tenant.** `TenantsController.Create(TenantConnectionDto)` records the display
  name, directory id, client id, the Key Vault URI of the credential, the target maturity level
  (`L1` or `L2`) and the execution mode (`Live` or `Simulation`). The product database stores the
  secret's URI only, never its value.
- **2. Build the smallest permission set.** The onboarding script's consent list is built from the
  `RequiredScopes` of the actions on **enabled** controls, so disabling a benchmark section shrinks
  the permission ask and every permission requested is justified by a control the customer asked
  for.
- **3. Consent, once.** A global administrator grants that permission set to the one multi-tenant
  app registration. Azure subscriptions are delegated through Azure Lighthouse with a
  purpose-built role covering only the resource types the Azure catalog touches.
- **4. Prove the connection.** `ConnectorHealthProbe.ProbeAsync(tenant, workload)` runs a
  reachability and consent probe per workload — Graph, Exchange Online, Teams, SharePoint, ARM —
  using `IControlExecutor.IsAvailableAsync`. Results are stored as `ConnectorHealthCheck` rows and
  surfaced on the tenant page, so a missing consent appears as one amber connector rather than
  sixty failed controls.

## 4.2 Baseline scan — steps 5 to 8

- **5. Start the scan.** `AssessmentsController.Run(tenantId, targetLevel)` validates the request,
  enqueues a `ScanRequest` on `IScanQueue` and returns `302`. The page polls
  `GET /Assessments/Status/{id}`, which is what carries the "baseline scan under 15 minutes"
  requirement without holding a request open.
- **6. Run every enabled control.** `ScanWorker` drains the queue and calls
  `AssessmentService.RunAsync`, which loads the enabled controls with their actions and assertion
  rules, creates the `Assessment` row, appends `AssessmentStarted` to the audit chain, and fans out
  with `Parallel.ForEachAsync` at `ScanOptions.MaxConcurrency` (default 8). Executors are stateless
  and never touch the `DbContext`, so the fan-out needs no locking; every write happens on the
  calling thread once the wave completes.
- **7. Read the tenant.** Per control, the audit action names an executor and the executor runs the
  payload: PowerShell in a child `pwsh` process for Exchange Online, Teams and SharePoint; HTTP for
  Graph, ARM and Resource Graph. This phase is read-only.
- **8. Verdict, reason and gaps.** `AssertionEvaluator.Evaluate(json, rules, logic)` resolves each
  rule's path, applies its operator and renders its failure message. Results are persisted as
  immutable `ControlResult` rows, failures are promoted into `Finding` rows, and the posture score
  is written onto the assessment. `AssessmentCompleted` is appended to the audit chain.

**Outcomes and their effect on the score**

| Outcome | Meaning | Effect on score |
|---|---|---|
| `Pass` | Assertions satisfied | Numerator and denominator |
| `Fail` | At least one assertion failed | Denominator only; raises or refreshes a finding |
| `Error` | Executor failed, or output was not JSON | Excluded; reported separately |
| `Manual` | Manual executor, or no assertions configured | Excluded; stays in the roadmap |
| `Skipped` | Level above the tenant's target | Excluded, with an explicit out-of-scope reason |

**Scoring.** Posture is severity-weighted, not a control count:

```text
weight(control) = RiskWeight (1-10) × Severity (Low 1 … Critical 4)
posture         = 100 × Σ weight(passed) / Σ weight(passed + failed)
```

Errored and manual controls are excluded from the denominator and surfaced separately: an
unreachable control is not evidence of a failure, and it must not be quietly counted as a pass
either.

**Assertion contract.** Paths are deliberately smaller than JSONPath — the document root, a
case-insensitive property, a nested walk (`a.b.c`), an array index (`value[0].state`) and one
wildcard projection (`value[*].properties.httpsOnly`). A single object that PowerShell rendered
as a one-item array is unwrapped transparently. Operators cover equality, projections
(`AllEqual` / `AnyEqual`), truthiness, containment, numeric comparison and `Between`, emptiness,
`Regex` with a two-second timeout, the `Count*` family and `Exists` / `NotExists`. `AssertionLogic`
is `All` (default) or `Any`. **A missing path fails every value comparison** — silently passing a
control because the tenant did not return the expected property is the worst possible failure mode
for a compliance tool. Failure messages take `{actual}`, `{expected}`, `{secondary}`, `{path}` and
`{count}`, and the rule's hint becomes the "what needs to be done" column in gap analysis.

**Findings outlive assessments.** `ControlResult` rows are immutable evidence. A failure is promoted
into a `Finding` that persists across scans, so the `Open → Approved → Remediated → Verified`
lifecycle and its audit trail survive. A control that starts passing again closes its finding as
`Verified`; a control that regresses reopens the same finding rather than creating a duplicate.

## 4.3 Plan and rehearse — steps 9 to 12

- **9. Pick a gap.** From the roadmap, ordered by risk and effort.
- **10. The agent writes the fix.** `PolicyDrivenRemediationAgent.PlanAsync(finding)` builds the
  steps from the control's actions, renders the script with `{{token}}` substitution, computes the
  blast radius, derives the impact tier, and decides whether approval is required and how many
  signatures. The result is a `RemediationTask` carrying the rendered script, the blast radius,
  whether the change is reversible, and the signature count.
- **11. Rehearse.** `RemediationService.DryRunAsync` executes with `DryRun = true`. PowerShell uses
  a `-WhatIf` variant where the catalog publishes one, and otherwise returns the rendered payload as
  a preview rather than guessing at a safe subset of somebody else's script. For descriptor-based
  executors, `GET` and `HEAD` are reads and anything else is refused outright. Nothing is written.
- **12. Attach the rehearsal.** The `RemediationExecution { Kind = DryRun }` row is attached to the
  task and to the audit chain. The approver sees the same script that will run, byte for byte — not
  a description of it.

**Blast radius.** `BlastRadiusAnalyzer.Analyze(evidence, parameters)` reads the reserved parameters
on the action: `impactScope` (`tenant` | `users` | `resources` | `policies`), `impactPath`,
`impactNamePath`, `impactValuePath`, `impactObjectType`, `proposedValue`, `reversible` and
`estimatedSeconds`. It returns counters plus the impacted objects with their current and proposed
values, which is what the approver reads.

**Impact tier is derived, not declared.** It combines the control's severity with whether the
workbook's "User impact" column says anything other than "No Impact", and is forced to `Critical`
for a destructive action.

## 4.4 Approve — steps 13 and 14

- **13. Review and sign.** `ApprovalsController.Decide(requestId, decision, comment)` is restricted
  to the CISO role. `ApprovalService.RecordDecisionAsync` rejects an approver who has already signed
  the same request, which is what makes "two distinct approvers" real. Rejecting sends the task back
  to step 9.
- **14. Gates re-checked at the moment of writing.** `RemediationService.ExecuteAsync` re-evaluates
  the gate chain before anything is written — an approval granted an hour ago cannot authorise a
  write whose preconditions have since changed.

| # | Gate | Rule | Where |
|---|---|---|---|
| 1 | First remediation | The first fix on any tenant always stops at the human gate, whatever its severity | `AgentPolicyOptions.RequireApprovalOnFirstRemediation` |
| 2 | Severity threshold | Medium and above requires a signature | `ApprovalThreshold` |
| 3 | Multi-signature | Critical impact or a destructive action requires two **distinct** approvers | `MultiSignatureThreshold` |
| 4 | Large blast radius | Above 250 impacted objects a second approver is added automatically | `LargeBlastRadiusThreshold` |
| 5 | Licence gate | A control needing an SKU the tenant lacks can never execute, approved or not | `RemediationService.ExecuteAsync` |
| 6 | Dry run | Where no `-WhatIf` variant is published, the rehearsal renders the payload rather than guessing at a safe subset of it | `PowerShellExecutor`, `HttpApiExecutor` |
| 7 | Snapshot integrity | Rollback refuses to restore a state whose hash no longer matches | `RemediationService.RollbackAsync` |
| 8 | Timeout | Every payload runs in a child process with a hard kill | `PowerShellExecutor` |
| 9 | Maintenance window | Batch waves execute only inside the tenant's window | `MaintenanceWindowWorker` |
| 10 | Per-task isolation | One failure in a wave does not abort the rest | `MaintenanceWindowWorker` |

Gates 1 to 4 decide who has to sign. Gates 5 to 10 decide whether the write is allowed to happen at
all, and cannot be signed away. A licence gap becomes a `ServiceEscalation` and a Pax8 quote rather
than a failed technical task.

## 4.5 Apply the fix — steps 15 to 17

- **15. Capture the way back.** `SnapshotService.CaptureAsync` runs the control's snapshot action —
  or its audit action — *now*, never from a cached scan, and stores the flat JSON of the settings the
  fix is about to change together with a SHA-256 of the canonical payload.
- **16. Apply the change.** The executor runs the approved payload. PowerShell is spawned out of
  process (`pwsh -NoProfile -NonInteractive -File`), with the tenant secret injected as an
  environment variable on the child process so it never lands in the generated script file, a hard
  timeout that kills the whole process tree, a backwards scan of the transcript for the trailing JSON
  document, and deletion of the scratch script in a `finally`. Running out of process is deliberate:
  a runaway or hostile payload cannot take the web application down with it, and the process boundary
  is the natural place to enforce the timeout.
- **17. Record the outcome.** A `RemediationExecution { Kind = Execute }` row captures success,
  output, transcript, duration and who ran it. A failure leaves the finding open, keeps the snapshot,
  and does not stop the other tasks in the same wave.

**Payload contracts.** PowerShell payloads emit JSON as the last thing they write, using
`Select-Object` rather than `Format-List` — `Format-*` emits formatting records that do not serialise
usefully, which is the single most common authoring mistake. Graph, ARM and HTTP payloads are request
descriptors: `{ method, path, emulatorKey, select, body }`, where `method` decides read versus write,
`select` unwraps a property before assertions run, and `emulatorKey` names the state key used in
simulation. Parameters are substituted before **both** preview and execution, and values pass a
per-runtime allow-list that drops anything able to chain a second statement (`;`, `|`, `&`, a
backtick, a newline), so a tampered catalog row cannot become remote code execution.

## 4.6 Verify — steps 18 to 20

- **18. Re-check the control.** `AssessmentService.RunForControlAsync(tenantId, controlId)` runs the
  same audit action, through the same executor, against the same assertion rules, as
  `AssessmentKind.Verification`.
- **19. New state returned.** The evidence for the auditor is the tenant's answer, not the agent's
  claim.
- **20. Pass closes the finding as `Verified`.** A fail leaves the finding open and marks the task
  failed, with the rollback point still held. The next full scan re-checks it regardless.

## 4.7 Roll back — steps 21 to 24

- **21. Ask for the change to be reversed.** Available whether the fix passed or failed, for as long
  as the snapshot still matches.
- **22. Verify, then replay.** `SnapshotService.VerifyAsync` re-reads the live state and compares the
  hash. On a mismatch the rollback is **refused** rather than making a second unplanned change.
  Otherwise the captured values are substituted into the control's rollback payload —
  `Set-OrganizationConfig -AuditDisabled {{AuditDisabled}}` — and replayed through the same executor
  that made the change.
- **23. Original settings restored**, then re-verified exactly as in step 18.
- **24. The gap reopens** with its history intact, ready to be planned again. Controls whose state is
  a list rather than a set of scalars publish no rollback action; the preview marks those
  non-reversible and warns the approver up front, which is honest, rather than failing at rollback
  time.

## 4.8 Executor contract

```csharp
public interface IControlExecutor
{
    ExecutorType ExecutorType { get; }
    Task<bool> IsAvailableAsync(CancellationToken ct = default);
    Task<ExecutionResult> ExecuteAsync(ExecutionRequest request);
}
```

`ExecutionRequest` carries the tenant connection, the control action, the rendered payload, the
parameters, the execution mode, the dry-run flag, the timeout, the workload module and the required
scopes. `ExecutionResult` carries success, the JSON the assertions run against, the transcript the
auditor reads, the duration, the exit code and any error. Supporting a new runtime — Azure CLI,
Kusto, an HTTP API on a partner product — is one class implementing this interface plus one DI
registration; the scan engine, the remediation pipeline, the safety gates and the UI do not change.

## 4.9 Simulation mode

Every executor honours `TenantConnection.ExecutionMode`. In `Simulation`, the same catalog payloads
run against a deterministic per-tenant JSON state document. For PowerShell this is not a stub layer:
`AgTenantEmulator.psm1` installs a `CommandNotFoundAction` handler, so any `Verb-Noun` that
PowerShell cannot resolve is served from the state file — read verbs return the stored object, write
verbs merge their named parameters back into it. Because the state is genuinely mutated, the whole
loop is exercised end to end without a tenant: the scan fails, the fix changes the state, the
verification re-scan passes, and the rollback puts the original value back. This is what makes the
pipeline demonstrable in a sales conversation, testable in CI, and safe to develop against.

---

# 5. DB Changes

The schema is the design: it is what makes controls data, findings durable and rollback possible.
The changes below are expressed as the tables and constraints to create, in dependency order.

## 5.1 Catalog tables

| Table | Columns of note |
|---|---|
| `ControlDefinitions` | `Id` (PK); `Benchmark` + `VendorReference` (**unique** — the loader's upsert key); `Level` (`L1`/`L2`); `Title`, `Description`, `Rationale`; `Severity`; `Domain`; `AuditProcedure` and `RemediationProcedure` (verbatim workbook text); `UserImpact`; `RequiredLicence`; `CisCriticalSecurityControl`; `NistCsfFunction`; `NistCsfCategory`; `RiskWeight` (1-10); `EffortWeight`; `Enabled` |
| `ControlActions` | `Id` (PK); `ControlDefinitionId` (FK); `Kind` (`Audit`/`Remediate`/`Rollback`/`Snapshot`); `Executor`; `Module`; `RequiredScopes`; `Payload` (script text or JSON descriptor); `ParametersJson`; `AssertionLogic` (`All`/`Any`) |
| `AssertionRules` | `Id` (PK); `ControlActionId` (FK); `Path`; `Operator`; `Expected`; `Secondary`; `FailureMessage`; `Hint`; `Order` |

## 5.2 Tenant and scan tables

| Table | Columns of note |
|---|---|
| `TenantConnections` | `Id` (PK); `DisplayName`; `TenantId`; `ClientId`; `SecretUri` (Key Vault URI only); `ExecutionMode` (`Live`/`Simulation`); `TargetLevel`; `SkusJson`; maintenance window; `HasRemediatedBefore` (drives the first-remediation gate) |
| `ConnectorHealthChecks` | `Id` (PK); `TenantConnectionId` (FK); `Workload`; `Healthy`; `Detail`; `CheckedAt` |
| `Assessments` | `Id` (PK); `TenantConnectionId` (FK); `Kind` (`Baseline`/`Verification`); `TargetLevel`; `Status`; `StartedAt`; `CompletedAt`; `PostureScore`; `PassedWeight`; `FailedWeight`; `ExcludedCount` |
| `ControlResults` | `Id` (PK); `AssessmentId` (FK); `ControlDefinitionId` (FK); `Outcome`; `Reason`; `RequiredAction`; `EvidenceJson`; `Transcript`; `ExecutorType`; `ExecutionMode`; `DurationMs`; `ExecutedAt`. **Insert-only** — no update path |
| `Findings` | `Id` (PK); `TenantConnectionId` (FK); `ControlDefinitionId` (FK); `LatestControlResultId` (FK); `Status` (`Open`/`Approved`/`Remediated`/`Verified`); `Severity`; `Reason`; `RequiredAction`; `FirstSeenAt`; `LastSeenAt`; `VerifiedAt`; `ReopenCount` |

## 5.3 Remediation, approval and rollback tables

| Table | Columns of note |
|---|---|
| `RemediationTasks` | `Id` (PK); `FindingId` (FK); `RemediationBatchId` (FK, nullable); `ConfigurationSnapshotId` (FK, null until the moment before the write); `Status`; `ImpactTier`; `RenderedScript`; `BlastRadiusJson`; `Reversible`; `RequiresApproval`; `RequiredSignatures`; `EstimatedSeconds` |
| `RemediationExecutions` | `Id` (PK); `RemediationTaskId` (FK); `Kind` (`DryRun`/`Snapshot`/`Execute`/`Rollback`); `Success`; `Output`; `Transcript`; `DurationMs`; `ExecutedBy`; `ExecutedAt` |
| `RemediationBatches` | `Id` (PK); `TenantConnectionId` (FK); `WindowStart`; `WindowEnd`; `Status` |
| `ApprovalRequests` | `Id` (PK); `RemediationTaskId` (FK); `Status` (`Pending`/`Approved`/`Rejected`/`Expired`); `RequiredSignatures`; `RequestedBy`; `RequestedAt`; `ExpiresAt` |
| `ApprovalSignatures` | `Id` (PK); `ApprovalRequestId` (FK); `ApproverId`; `Decision`; `Comment`; `SignedAt`; **unique `(ApprovalRequestId, ApproverId)`** |
| `ConfigurationSnapshots` | `Id` (PK); `RemediationTaskId` (FK); `ControlDefinitionId` (FK); `Payload` (flat JSON of the settings the fix changes); `Sha256`; `CapturedAt`; `CapturedBy` |
| `ServiceEscalations` | `Id` (PK); `FindingId` (FK); `Kind` (`Licence`/`Service`); `Sku`; `Seats`; `Reason`; `QuoteReference`; `RaisedAt`; `RaisedBy` |

## 5.4 Audit table

| Table | Columns of note |
|---|---|
| `AuditLogEntries` | `Id` (PK); `Sequence` (**bigint identity, unique** — the monotonic key everything orders by); `Actor`; `Action`; `Subject`; `PayloadJson` (includes the rendered script for a write); `CorrelationId`; `OccurredAt`; `PreviousHash`; `Hash` = SHA-256 of `PreviousHash` + the canonical entry. **Append-only: the `DbContext` exposes no update or delete path** |

## 5.5 Constraints and indexes that carry a rule

- **Unique `(Benchmark, VendorReference)`** on `ControlDefinitions` — makes the catalog loader
  idempotent and safe to re-run after a benchmark revision without losing findings history.
- **Unique `(ApprovalRequestId, ApproverId)`** on `ApprovalSignatures` — makes "two **distinct**
  approvers" a database constraint rather than a code convention.
- **Unique `Sequence`** on `AuditLogEntries`, plus no update/delete mapping — breaking a link in the
  chain requires database-level access, and the Purview mirror still disagrees.
- **`Findings.LatestControlResultId`** — the finding points at its current evidence while the
  historical results stay immutable.
- **`RemediationTasks.ConfigurationSnapshotId`** nullable — populated only in the moment before the
  write, which is exactly when the rollback point is created.
- Supporting indexes: `ControlResults (AssessmentId, ControlDefinitionId)`,
  `Findings (TenantConnectionId, Status)`, `RemediationTasks (FindingId, Status)`,
  `ConnectorHealthChecks (TenantConnectionId, Workload)`.

## 5.6 Migration and rollout notes

- EF Core migrations, one per stage of the delivery plan; `AgOneSafeDbContext` maps enums through
  value converters and configures `AuditLogEntries` as append-only.
- **SQLite by default** so the sample runs with no infrastructure; `UseSqlite` becomes `UseSqlServer`
  in one line. SQLite cannot sort `DateTimeOffset`, which is why queries order by the monotonic key —
  keep that ordering when moving to SQL Server so behaviour does not change.
- Reference data is loaded, not migrated: `CatalogLoader.LoadPacksAsync` upserts the JSON packs under
  `App_Data/catalog/` on start-up or on demand, and the same run deep-merges each control's
  `emulatorState` into `App_Data/emulator/tenant-seed.json`.
- **A new control, a new benchmark section or a customer-specific control needs no schema change** —
  it is an insert through the loader or the workbook importer.
- Retention: `ControlResults` and `RemediationExecutions` carry transcripts and are the bulk of the
  data; agree a retention window per customer and archive rather than delete, because
  `AuditLogEntries` must remain continuous for `VerifyChainAsync` to pass.

---

# 6. Resource Management Based on PRD

## 6.1 Platform resources, traced to the requirement that drives them

| Resource | Driven by | Notes |
|---|---|---|
| App Service or Container App (Linux) | Web UI/API plus the hosted workers in one deployment | PowerShell payloads spawn child `pwsh` processes, so size for CPU and process headroom, not just requests; `pwsh` and the workload modules must be present in the image |
| Azure SQL Database | Catalog, evidence, tasks, approvals, audit chain | Start small; growth is driven by `ControlResults` and `RemediationExecutions` transcripts, not by control count |
| Azure Key Vault | "Token security: Key Vault only; never persisted in the product database" | One secret per customer tenant; the platform stores only the URI |
| Entra ID app registration (multi-tenant) | One deployment serving many customer tenants, with admin consent per tenant | Consent list generated from the `RequiredScopes` of enabled controls |
| Azure Lighthouse delegation | Azure resource controls | Purpose-built role covering only the resource types the Azure catalog touches |
| Microsoft Purview (customer tenant) | Immutable audit requirement | Receives a mirror of every audit entry |
| Application Insights / Log Analytics | Scan duration, executor failures, gate decisions | Needed to evidence the "baseline under 15 minutes" NFR in production |
| Blob storage | Evidence, gap analysis and audit exports | Only if exports are retained server-side |
| Pax8 connector endpoint | Licence gaps become quotes | MVP posts a local quote reference until configured |
| Environments | Safe change | Local (SQLite + Simulation), CI (SQLite in memory + real `pwsh`), Demo (Simulation only, no customer data), Pilot and Production (SQL Server, Live) |

## 6.2 People and skills, mapped to the work

| Role | Responsibility | Where it is needed |
|---|---|---|
| Solution architect / tech lead | Guards the "controls are data" boundary and the gate model; owns the interfaces | All stages, decisive in Stages 0-1 and 4-5 |
| .NET engineers | Domain, application services, EF Core, executors, workers, UI | Stages 0-6 |
| Security / M365 engineers (control authors) | Author each control: check payload, assertion rules, remediation and rollback payloads, emulator fixture | Stages 1-3 and 7, continuously afterwards |
| Azure platform engineer | App registration, consent, Lighthouse role, Key Vault, environments, deployment | Stages 6 and 9 |
| QA / automation | Operator table tests, gate tests, the full-loop simulation test, per-control acceptance | Stages 3-5 and 7 |
| Compliance / GRC lead | Confirms CIS wording, NIST mapping, evidence format and approval policy | Stages 1, 5, 8 |
| Delivery manager | Sequencing, dependencies, customer onboarding readiness | All stages |
| Support / operations | Connector health, maintenance windows, escalations, chain verification | Stage 9 onward |

**Catalogue authoring is the capacity question that matters.** The engine is finite work; the
catalogue is not. The importer brings in the inventory, the metadata and the NIST mapping in one
pass, but a control returns a verdict only once an engineer has written its assertion rules, and it
is only "done" once its verification and its rollback have both been observed. Plan control-authoring
capacity per benchmark section, and treat the import report's "waiting on assertion rules" list as
the backlog.

## 6.3 Runtime resource controls already in the design

- `ScanOptions.MaxConcurrency` (default 8) bounds scan fan-out; per-action timeouts bound each call.
- `AgentPolicyOptions.MaxConcurrentRemediations` and `DefaultActionTimeoutSeconds` bound the write
  path; `EstimatedSeconds` feeds maintenance-window planning so a wave that will not fit is not
  started.
- Executors run out of process with a hard kill, which keeps a runaway payload from consuming the web
  application.
- Tokens are cached per `(tenant, resource)` and secrets per request scope, which keeps Key Vault and
  Entra ID call volumes flat as control count grows.

---

# 7. End to End Delivery Plan with Bullets

Stages are sequenced by dependency. Each has an explicit exit criterion, because "done" for this
product is demonstrable behaviour, not code volume.

- **Stage 0 — Foundations**
  - Solution skeleton with the four projects and the inward dependency direction enforced.
  - `AgOneSafe.Domain` entities and enums; `IAgOneSafeDbContext` and `IControlExecutor` declared in
    Application.
  - EF Core with SQLite, first migration, CI running unit tests.
  - *Exit:* the solution builds, migrations apply, CI is green on an empty catalog.

- **Stage 1 — Control framework (controls become data)**
  - Catalog tables, `CatalogLoader` with idempotent upsert on `(Benchmark, VendorReference)`.
  - `AssertionEvaluator`, `JsonPathResolver`, `OperatorRegistry`, `FailureMessageFormatter`.
  - JSON authoring format under `App_Data/catalog/`, reviewable in a pull request.
  - *Exit:* a control expressed only as data produces a pass, a fail with a written reason, and a
    `Manual` outcome when it has no rules — with table tests per operator.

- **Stage 2 — Read path (measure)**
  - `PowerShellExecutor` and `MicrosoftGraphExecutor`; `ControlExecutorRegistry` resolution by
    `ExecutorType`.
  - `AssessmentService` with bounded concurrency, `ControlResult` persistence, finding upsert,
    `PostureScoreCalculator`.
  - `ScanWorker` and `IScanQueue`; assessment run/status/detail screens with evidence per control.
  - *Exit:* a baseline scan of the shipped catalog completes against a tenant (or the emulator),
    posture and gap analysis render, and every control shows its outcome, reason and the exact
    command that ran.

- **Stage 3 — Simulation mode (demonstrable and testable without a customer)**
  - `AgTenantEmulator.psm1` with the `CommandNotFoundAction` handler; `EmulatorSeedMerger` deep-merge
    of each control's `emulatorState`.
  - Descriptor-based emulation for Graph and ARM via `emulatorKey`.
  - *Exit:* the full loop runs in CI with no tenant — scan fails, fix changes state, verification
    passes, rollback restores — as an automated test.

- **Stage 4 — Write path (fix and reverse)**
  - `PolicyDrivenRemediationAgent`, `BlastRadiusAnalyzer`, `ParameterRenderer` and
    `PayloadSanitizer`.
  - `RemediationService`: plan, dry run, execute, rollback; `SnapshotService` with SHA-256 capture and
    verification.
  - Remediation screens: plan, blast-radius preview, rendered script, execution history.
  - *Exit:* a real control is planned, rehearsed, executed, verified and rolled back — and the
    verification re-scan, not the agent, is what flips it to `Verified`.

- **Stage 5 — Safety, approvals and evidence**
  - `AgentPolicyOptions` and the ten-gate chain, including the licence gate and
    `ServiceEscalationService`.
  - `ApprovalService` with multi-signature and the distinct-approver constraint; approval queue and
    signature history.
  - `AuditLogService` hash chain, `VerifyChainAsync`, and the audit screens.
  - `MaintenanceWindowWorker` and `RemediationBatch` waves with per-task isolation.
  - *Exit:* every gate is covered by a test that proves the write is refused; tampering with an audit
    row is detected and reported with the first broken link.

- **Stage 6 — Multi-tenant productionisation**
  - `KeyVaultSecretProvider`; an `Azure.Identity`-backed `ITokenProvider` to switch into Live mode.
  - Onboarding: consent-list generation from enabled controls, onboarding script, Lighthouse role
    definition, `ConnectorHealthProbe` per workload.
  - `UseSqlServer`, environment configuration, deployment pipeline, `PurviewAuditMirror`.
  - *Exit:* a real customer tenant is onboarded with least-privilege consent, all connectors report
    healthy, and a baseline scan runs Live within the 15-minute requirement.

- **Stage 7 — Scale the catalogue**
  - `WorkbookImporter`: verbatim text, single read-only pipeline promoted to a runnable audit action,
    trailing `| fl` rewritten, nothing invented.
  - Per-section authoring of assertion rules, remediation and rollback payloads, and emulator
    fixtures.
  - *Exit:* the customer's inventory is imported with its NIST mapping, the "waiting on assertion
    rules" list is the visible backlog, and each completed control has had its verification **and**
    its rollback observed.

- **Stage 8 — Reporting and the commercial loop**
  - Posture history, CIS to NIST CSF v2 coverage, executive summary, evidence and gap-analysis
    exports.
  - `Pax8McpClient` wired to the real connector so a licence gap becomes a quote.
  - *Exit:* an auditor can be handed evidence for a scan without an engineer preparing it, and a
    licence gap appears as a commercial action rather than an error.

- **Stage 9 — Hardening, pilot and go-live**
  - Performance against the NFRs; failure-injection on executors, timeouts and partial waves.
  - Security review of secret handling, parameter sanitisation and role gates.
  - Runbooks: connector health, chain verification, rollback, escalation; support handover.
  - Pilot tenant in Live with a restricted control set, then widen.
  - *Exit:* an agreed set of controls runs Live end to end on the pilot tenant, with evidence, and the
    rollback path has been exercised in anger at least once.

**Cross-cutting, every stage**

- A control is not done until its verification and its rollback have both been observed; that is the
  acceptance test.
- Every new executor arrives with a Simulation branch and a test, or it cannot be demonstrated in CI.
- Every gate change arrives with a test that proves a write is refused.
- The audit chain is verified in CI, so a schema or serialisation change that breaks it fails the
  build rather than the audit.
