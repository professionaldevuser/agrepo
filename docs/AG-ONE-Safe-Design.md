---
title: "AG ONE SAFE: Design Summary"
subtitle: "Introduction, High Level Diagram, Technical Flow, DB Changes, Resource Management, Delivery Plan"
---

# 1. Introduction

AG ONE SAFE is sold through the AG ONE Marketplace. A customer subscribes, chooses one of three
tiers, and the subscription creates them as a new tenant with the product listed in their AG ONE
dashboard. Launching it opens AG ONE SAFE, which runs as its own application.

There the customer's Admin connects their Entra tenant through a connector with admin consent, loads
the predefined control library that comes with their tier, and runs an assessment. Every control
returns a pass or a fail, and every fail carries the reason and the evidence. A failure can be fixed
in two ways: advisory remediation, where the in-house AI writes the guidance and steps and nothing
is changed, or agentic remediation, where the same AI plans the change, an Approver signs it, and
the platform applies it with a rollback point already captured. The customer can then generate and
download a report.

Two decisions shape the design. Controls are data rather than code, so a new control or an expanded
framework mapping is a database change, not a release. And nothing changes a customer tenant unless
a named person approved it and a way back exists. There are two roles: the Admin onboards, confirms
scope, runs assessments, reads results, requests remediation and downloads reports; the Approver
signs or rejects an agentic change and can order a rollback. An Admin cannot approve their own
request.

# 2. High Level Diagram

![AG ONE SAFE high level design. A full size copy of this and every other diagram is in the diagrams folder](../diagrams/exports/01-how-it-works-hld.png){width=6.1in}

| Part | What it is for |
|---|---|
| AG ONE Marketplace | Sells the product and its tiers, creates the tenant, records the tier, and hands the customer to AG ONE SAFE with their identity and role. |
| AG ONE SAFE | The product itself, serving every customer from one deployment: onboarding, scope, assessment, results, remediation, reporting. |
| Control library | 117 controls aligned to CIS and mapped to NIST, held once and reused by every customer, each with its category, runtime, check and rules. |
| Assessment engine | Runs each control by its own runtime and applies that control's own rules. It knows nothing about any specific control. |
| Remediation | Advisory writes guidance and changes nothing. Agentic plans the change, takes an approval, applies it and can reverse it. |
| Connectors | PowerShell for Exchange Online, Teams and SharePoint, Graph API for Entra ID and policy, MCP tool calls for anything exposing an MCP endpoint. |
| In-house AI | Writes advisory text and plans agentic changes. It never executes anything and never holds a customer credential. |
| SAFE database | One database for every customer and all tiers. The library is shared; customer data is separated by tenant. |
| Reporting | Built from the assessment results and the audit record, so a report is made of the evidence the platform worked from. |

The tiers decide what a customer can do. Tier 1 is assessment and reporting, Tier 2 adds advisory
remediation and scheduled re-assessment, and Tier 3 adds agentic remediation with approval,
verification and rollback. The tier comes from the subscription and is checked when a capability is
requested and again when a change would be written.

Every step writes to an append-only record that cannot be edited afterwards and is mirrored into the
customer's own audit log, so report evidence is a by-product of the work rather than a separate
exercise.

# 3. Technical Flow Diagram and Details

![End to end flow, from marketplace subscription to a downloaded report. Open the full size copy to read the step detail](../diagrams/exports/02-flow-marketplace-to-report.png){width=6.1in}

Everything before the approval either reads from the tenant or produces words. The only change to a
tenant happens after an Approver has signed.

- **Subscribe and provision.** The purchase records the tenant, the tier entitlement and the
  subscription state. A later upgrade or suspension takes effect on the next capability check, so a
  tier change needs no deployment.
- **Launch.** The hand-off passes the identity, tenant and tier in a signed, short-lived token. AG
  ONE SAFE re-reads the tenant and tier from its own database rather than trusting the token beyond
  identifying the user, who arrives as an Admin or an Approver.
- **Connect and consent.** The consent request is built only from the permissions the controls in
  that tier need, so a lower tier asks for less. The customer's global administrator consents, Azure
  is delegated for the Azure controls, and the credential reference is stored in a key vault. A
  health probe then confirms each connector, so a missing consent shows as one connector problem
  rather than a hundred failed controls.
- **Control scope.** The library is already in the database, so nothing is authored at onboarding.
  The platform selects the controls the tier includes, shows them by category, and lets the Admin
  exclude a category or a single control. The resolved scope is stored with each assessment, so an
  older assessment still explains itself after a tier change.
- **Assess.** The assessment is queued and runs in the background, so the request returns at once
  and the page polls for progress. Controls run several at a time, each with a timeout, and each is
  dispatched to the runtime it names.

| Runtime | How the control runs |
|---|---|
| PowerShell | The script runs in a separate process. The credential goes to the process, never into the script. A hard timeout stops a hang, and the result is the JSON the script prints last. |
| Graph API | The control carries a request descriptor. Reads are always allowed; anything that writes is refused unless the task has been approved. |
| MCP | The control names a server and a tool. Tools are discovered, arguments outside the tool schema are refused, and so is any tool the control did not name. |
| Azure Resource Manager | The same descriptor approach through the delegated Azure role, including tenant-wide inventory queries. |
| Manual | Returns a manual result with the written instruction, so the control stays visible instead of quietly passing. |

- **Results.** Each control's own rules decide the verdict, and the score is weighted by risk and
  severity rather than being a count. Controls that could not be reached, that have no rules yet, or
  that sit above the tenant's tier are excluded from the score and reported separately, because an
  unreachable control is neither a failure nor a pass. A failure becomes a finding that survives
  re-assessment, so a control that regresses reopens the same finding instead of creating a
  duplicate.
- **Remediate.** Both modes start from the same failed control, the same evidence and the same AI
  call, and the response is checked against a fixed schema before it is used. Advisory returns a
  summary, the impact, ordered steps, a copyable script where the control publishes one, and the
  result to expect; the finding stays open and the Admin can accept, defer with a date, or accept the
  risk. Agentic returns a plan: the change, the objects it will touch with current and proposed
  values, whether it can be reversed, and how many approvals it needs. The plan is rejected before
  anyone sees it if the command does not match the payload the control publishes, then rehearsed,
  signed, and executed only after the current settings have been captured and fingerprinted. The
  control is re-assessed afterwards and the tenant's own answer marks it fixed. A rollback replays
  the captured settings and is refused if anything else has moved them since.
- **Report.** The Admin asks for a report covering the tenant, a date range or one category. It is
  built from the results and the audit record and returned as a document or spreadsheet with a
  machine-readable evidence pack.

Before anything is written, all of these must hold: the tier allows the mode; the first agentic
change on a tenant stops for a human whatever its severity; medium severity and above needs a
signature; a critical, destructive or wide-reaching change needs two different approvers; the Admin
who asked cannot approve; a control needing a licence the customer does not own becomes a quote
instead of running; the rehearsal must not write; the rollback point must still match; every payload
runs with a hard timeout and one failure never stops the rest; batched changes run only inside the
maintenance window; and the AI cannot widen a payload beyond what the control publishes.

# 4. DB Changes

One database serves every customer and all three tiers. The control library, its categories, the
tiers and the framework mappings are shared. Everything belonging to a customer carries a tenant
identifier and is filtered on it, so a query cannot cross tenants.

| Change | Tables |
|---|---|
| New: marketplace and entitlement | Subscriptions, with the marketplace reference, tenant, product, tier and state. Tiers and TierCapabilities, one row per capability per tier. TenantScopeExclusions, recording what an Admin took out of scope and why. |
| Changed: control library | ControlDefinitions gains a category, a runtime and a minimum tier, and its unique key becomes framework plus control reference. New ControlCategories. New ControlFrameworkMappings holding CIS and NIST references, many per control. |
| Changed: remediation | RemediationTasks gains a mode of advisory or agentic and records the AI model version and prompt. New Advisories, with the summary, impact, steps, script, references and acceptance state. |
| New: output | Reports, with the request, range, format, build state, stored file and its hash. |
| Unchanged | Tenants and connector health, assessments and results, findings, remediation executions and batches, approval requests and signatures, configuration snapshots, licence escalations, audit record. |

Four constraints carry a rule rather than describing data. Framework plus control reference is
unique, so the loader can be re-run without duplicating or losing history. The marketplace
subscription reference is unique, so a repeated event cannot create a second tenant. An approval
request and approver pair is unique, which makes two different approvers a database rule rather than
a convention. And the audit record has no update or delete path.

The database runs on SQL Server for shared environments and on a file database locally and in
continuous integration. Adding a control, category, framework mapping, provider or tier capability
needs no schema change.

# 5. Resource Management Based on PRD

The team is one lead and four developers, and a sprint is two weeks, which is fifty person-days on
paper. The lead spends roughly half their time on design, review and onboarding, so planned capacity
is about forty five person-days per sprint and the schedule below assumes that.

| Person | Owns | Busiest in |
|---|---|---|
| Lead | Architecture, the boundary that keeps controls as data, the approval and safety rules, code review, the onboarding runbook | Every sprint |
| Developer 1 | Control library and assessment engine: loader, categories, framework mappings, rules engine, scoring | Sprints 1 to 4 |
| Developer 2 | Connectors and runtimes: PowerShell, Graph API, MCP, and the simulator used for demonstrations and tests | Sprints 1 to 4 |
| Developer 3 | Marketplace integration, tenancy and tiers, the interface, results screens and reporting | Sprints 2 to 5 |
| Developer 4 | The AI integration, advisory remediation, then the agentic plan, approvals and rollback | Sprints 3 to 6 |

Control authoring continues after the platform is finished. Each of the 117 controls needs a check,
the rules that decide pass or fail, remediation content and a fixture so it can be tested without a
customer. Developers 1 and 2 author them with the lead reviewing, and the number still waiting on
rules is tracked as a backlog with a burn-down.

Customer onboarding is manual today. It needs a written runbook, a named owner for each step from
subscription through consent to the first assessment, and enough people to run more than one
onboarding at a time. The lead owns that definition, and the runbook is also the specification for
automating it later.

The platform needs an application service sized for the separate processes the PowerShell controls
create, one SQL database, a key vault for credentials, a multi-tenant application registration and
consent flow, a delegated Azure role, capacity on the AI service, report storage and monitoring.
Environments are local, continuous integration, a demonstration environment with no customer data,
and production.

# 6. End to End Delivery Plan with Bullets

Eight sprints of two weeks. Each sprint has one outcome that can be shown to somebody.

- **Sprint 1. Foundations and control framework.** A control held only in the database produces a
  pass, a fail with a written reason, and a manual result when it has no rules yet.
- **Sprint 2. Marketplace, tenancy and onboarding.** Subscription hand-off, tenant creation, tiers
  and capability checks, connector and consent flow, connector health. A customer can be taken from
  purchase to healthy connectors by following the runbook.
- **Sprint 3. Assessment.** The three runtimes, controls running in parallel with timeouts, results
  stored as evidence, and the simulator. A full assessment runs against a real tenant and against the
  simulator, showing each control's outcome, reason and command.
- **Sprint 4. Results and reporting.** Results by category and framework, the weighted score,
  findings that survive re-assessment, report generation and download. Tier 1 can be sold.
- **Sprint 5. Advisory remediation.** The AI integration, response schema and validation, advisory
  content, acceptance and deferral, scheduled re-assessment. Every failed control produces guidance an
  engineer can act on. Tier 2 complete.
- **Sprint 6. Agentic remediation.** Plan generation and validation, rehearsal, approvals with two
  different approvers, the rollback point, execution, verification and rollback. A real control is
  planned, signed, applied, verified and reversed. Tier 3 complete.
- **Sprint 7. Complete the library.** The remaining controls with rules, remediation content,
  mappings and fixtures, plus workbook import for customer inventory. All 117 controls assess.
- **Sprint 8. Hardening and go-live.** Performance, failure handling including the AI being
  unavailable, a security review, operational runbooks, and a pilot customer per tier.

## Sprint 1 in detail, the next two weeks

Week one:

- **Lead.** Confirm the data model for the library, categories and mappings, agree the control pack
  format with Developer 1, start the onboarding runbook, set up branch, review and build rules.
- **Developer 1.** Solution structure, library tables and the first migration, and the loader
  reading a pack into controls, actions and mappings.
- **Developer 2.** The runtime contract and resolver, and PowerShell working end to end for one
  read-only control including the separate process and timeout.
- **Developer 3.** The data model for tenants, subscriptions and tiers, the capability check, and a
  first screen listing the library by category.
- **Developer 4.** The rules engine: paths, operators and the written failure message, with a test
  per operator.

Week two:

- **Lead.** Review the loader and rules engine against the design, fix the scope rule of tier
  controls minus tenant exclusions, finish the runbook draft, prepare the sprint review.
- **Developer 1.** Make the loader repeatable so re-running it changes nothing, and prove it, then
  author six controls across three categories as the first real content.
- **Developer 2.** Graph API working for one read-only control, and the simulator for PowerShell so
  the same control runs with no customer tenant.
- **Developer 3.** Store a tenant and its tier from a simulated subscription event, then show the
  controls in scope for that tier and allow a category to be excluded.
- **Developer 4.** Wire the rules engine into a single control run so it produces a pass, a fail with
  a reason and a manual result, with continuous integration running the whole test set.

What has to be true at the end of the sprint:

- A control held only as data produces a pass, a fail with a written reason, and a manual result.
- The loader can run twice with no duplicates and no lost history.
- One control runs through PowerShell and one through Graph API, and the PowerShell one also runs
  against the simulator with no customer tenant.
- A tenant exists with a tier, and the controls in scope for it can be listed and narrowed.
- Continuous integration runs the tests on every change and the review rules are in force.
- The onboarding runbook exists in draft with an owner for each step.

Two rules carry through every sprint: a control is not finished until its verification and its
rollback have both been seen working, and every safety rule arrives with a test proving a change is
refused.
