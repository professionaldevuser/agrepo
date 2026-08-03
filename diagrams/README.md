# AG ONE SAFE — draw.io diagram set

Eleven draw.io pages: three that fit on a slide, then eight that go down to
individual functions, columns, options and branches.

**Source of truth:** [`ag-one-safe-end-to-end.drawio`](ag-one-safe-end-to-end.drawio)
— one file, eleven pages. Rendered copies live in [`exports/`](exports), and the
design document that embeds them is [`../docs`](../docs).

The product these pages describe: a customer subscribes to **AG ONE SAFE** from
the **AG ONE Marketplace** and picks a tier; the subscription creates their
tenant; launching the product opens the separate SAFE app service; the customer's
**Admin** connects their Entra tenant and consents, loads the predefined control
library for their tier, and runs an assessment by control type (PowerShell, Graph
API, MCP); failures come back with the reason; remediation is either **advisory**
(the in-house AI writes the guidance, nothing changes) or **agentic** (the AI
plans it, an **Approver** signs it, the platform applies it with a rollback point
held); and the customer downloads a report.

## The pages

| Page | Name | What it answers |
|---|---|---|
| 1 | **00 · Executive view** | The highest-level page: the six-stage journey from marketplace subscription to a downloaded report, the three tiers, the two roles, the two remediation modes, and where the in-house AI is used. One slide, no jargon. |
| 2 | **01 · How it works (HLD)** | The high-level design: the AG ONE Marketplace, the separate AG ONE SAFE deployment and what is inside it, the in-house AI service and its boundary, the single tier-aware database, and the customer tenant. |
| 3 | **02 · Flow — marketplace to report** | One pass end to end as a cross-functional flow: 23 numbered steps across seven lanes (Admin, Approver, AG ONE Marketplace, AG ONE SAFE, in-house AI, customer tenant, audit and reports), including the advisory / agentic fork and the single write. |
| 4 | **03 · End-to-end (low level, with functions)** | The whole platform on one canvas: nine layer swimlanes, every type named, every method/option/column listed inside its box, and colour-coded connectors for the assessment, remediation, audit, library and health paths, with a key at the foot. |
| 5 | **04 · Assessment flow (low level)** | Controller → queue → worker → `AssessmentService.RunAsync`, the tier-scoped control load, the per-control body that runs 8-at-a-time and dispatches by control type, the per-assertion body, every branch that yields `Skipped` / `Error` / `Manual`, and the scoring formula. |
| 6 | **05 · Remediation — advisory + agentic (low level)** | Both modes from one AI call: the entitlement gate, the advisory output and its guard-rails, the agentic plan and its validation, the approval with separation of duties, the snapshot, the write, the verification and the rollback — beside the twelve-gate chain. |
| 7 | **06 · Control types + Simulation mode (low level)** | `IControlExecutor` and its contract; `PowerShellExecutor.ExecuteAsync` step by step; the Graph/ARM descriptor pipeline; `McpExecutor` with tool discovery and schema-checked arguments; and how the tenant emulator serves and mutates `tenant-seed.json`. |
| 8 | **07 · Type map + method signatures** | Domain / Application / Infrastructure / Web with method signatures, including the AI client, the entitlement service, the advisory service and the report builder, plus the DI composition root. |
| 9 | **08 · Data model (tables + columns)** | Every table with its columns: the global control library with categories, execution types, tiers and framework mappings; the tenant-segregated assessment, advisory, agentic and report data; and the keys that carry a rule. |
| 10 | **09 · Control library** | The 117-control library: the pack an engineer authors, what the loader does with it, the reserved blast-radius parameters, the path/operator/message authoring rules, and the workbook importer's decision tree. |
| 11 | **10 · Roles, consent + audit chain** | Onboarding and least-privilege consent, the two roles and exactly what each may do, where a credential is at every moment, the payload-injection defence including the AI path, and the SHA-256 audit chain entry by entry. |

Pages 1–3 are the ones to present. Pages 4–11 are the ones to build from: every
box on the first three pages has a corresponding box, method or column further
in.

Page numbers are assigned by the order of `BUILDERS` in `generate.py`, so
reordering the set is a one-line change.

## Opening and editing

* **Web:** [app.diagrams.net](https://app.diagrams.net) → *File ▸ Open from ▸ Device*.
* **Desktop:** [draw.io desktop](https://github.com/jgraph/drawio-desktop/releases).
* **VS Code / Cursor:** the *Draw.io Integration* extension opens `.drawio` files in a tab.
* **Confluence / Jira:** the draw.io app imports the file as-is; each page becomes a selectable diagram.

The file is stored as uncompressed mxGraph XML, so it also diffs and reviews
sensibly in a pull request.

Page 4 is a large canvas (3800 × 3480). Open it and press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>H</kbd>
(*Reset View / Fit Page*) first, then zoom into a lane.

## Regenerating

The pages are generated, so a change to the design is a change to one Python
file rather than a manual drag of forty boxes.

```bash
python3 diagrams/generate.py                 # writes ag-one-safe-end-to-end.drawio
python3 diagrams/validate.py diagrams/ag-one-safe-end-to-end.drawio
diagrams/export.sh                           # PDF + PNG into diagrams/exports (needs draw.io desktop)
```

| File | Role |
|---|---|
| `drawio_lib.py` | mxGraph emitter: pages, swimlanes, cards, stores, branch nodes, edges with ports and waypoints, plus the label measurement used to size boxes |
| `page_exec.py`, `page_hld.py`, `page_flow.py` | the three presentable pages |
| `page_*.py` | one module per page |
| `generate.py` | builds every page into the single `.drawio` file |
| `validate.py` | fails on a duplicate id, an edge pointing at a missing cell, a box outside its parent, two boxes overlapping, or a label taller than its box |
| `export.sh` | renders the PDF and the PNG previews |

`validate.py` is the useful part of the toolchain: draw.io silently refuses to
render a page whose XML references a missing cell, and a label that outgrows its
box is easy to miss in a 60-box diagram.

### Layout conventions on page 4 (the large one)

Worth knowing before editing it:

* Nine horizontal swimlanes, one per layer, on a shared nine-column grid — so a
  box in one lane sits directly above the box it calls in the next lane and the
  connector is a straight vertical line.
* Column 0 and the column gaps at x = 886, 2502, 2906 and 3310 are kept free of
  boxes. Long connectors run down those channels instead of over cards.
* A connector's horizontal runs happen in the 34 px band between two lanes.
* Where a connector only had a column gap to put a label in, it carries the bare
  step id and the wording lives in the connector key at the foot of the page.

## A note on names

The design documents name many types and members directly — `IControlExecutor`
with `ExecutorType` / `IsAvailableAsync` / `ExecuteAsync`, `ExecutionRequest`,
`ExecutionResult`, `IAgOneSafeDbContext`, `AssessmentService.RunAsync`,
`AssertionEvaluator`, `RemediationService.ExecuteAsync` and `RollbackAsync`,
`PolicyDrivenRemediationAgent` behind `IRemediationAgent`, the
`AgentPolicyOptions` thresholds, `PowerShellExecutor`, `HttpApiExecutor`,
`ManualExecutor`, `ScanWorker`, `MaintenanceWindowWorker`,
`ClientCredentialsTokenProvider`, `VerifyChainAsync`, `AgTenantEmulator.psm1`,
every entity in the ER model, the workbook column mapping, the operator list,
the path syntax, the outcome set, the failure-message placeholders and the
reserved blast-radius parameters. Those appear here as written.

The rest — controller action signatures, `IScanQueue` / `ScanRequest`, the
private step methods of `AssessmentService`, `ControlExecutorRegistry`,
`JsonPathResolver`, `OperatorRegistry`, `FailureMessageFormatter`,
`PostureScoreCalculator`, `AuditLogService`, `SnapshotService`,
`ApprovalService`, `ParameterRenderer` / `PayloadSanitizer`, `LicenceGate`,
`ServiceEscalationService`, `ConnectorHealthProbe`, `CatalogLoader`,
`WorkbookImporter`, `EmulatorSeedMerger`, `KeyVaultSecretProvider`,
`PurviewAuditMirror`, `Pax8McpClient`, the column lists and the enum members —
is the natural naming implied by the design rather than a quotation from it. If
the diagrams are checked against `src/AgOneSafe`, expect those to be where the
wording differs, and treat the code as authoritative.
