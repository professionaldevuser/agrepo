# AG ONE Safe — draw.io diagram set

Nine draw.io pages: one high-level design that fits on a slide, then eight
low-level pages that go down to individual functions, columns, options and
branches.

**Source of truth:** [`ag-one-safe-end-to-end.drawio`](ag-one-safe-end-to-end.drawio)
— one file, nine pages. Rendered copies live in [`exports/`](exports).

Everything on these pages is derived from *AG ONE Safe — Solution Design* and
*Control Framework Specification*.

## The pages

| Page | Name | What it answers |
|---|---|---|
| 1 | **00 · How it works (HLD)** | The high-level design, for a CISO, a delivery lead or a first conversation: the eight-step loop from onboarding to rollback, the platform's pieces and what each is for, what it talks to in the customer tenant, and the four reasons it can be trusted with a live tenant. No method names anywhere. |
| 2 | **01 · End-to-end (low level, with functions)** | The whole platform on one canvas: nine layer swimlanes from the browser down to the customer tenant, every type named, every method/option/column listed inside its box, and colour-coded connectors for the scan path (S1…S24), the remediation path (R1…R18), the audit path (A1…A6), the catalog path (C1…C8) and the health probe (H1). A connector key at the foot spells out every step id. |
| 3 | **02 · Scan flow (low level)** | `AssessmentsController.Run` → `IScanQueue` → `ScanWorker` → `AssessmentService.RunAsync`, then the per-control body that runs 8-at-a-time and the per-assertion body inside it — including every branch that produces `Skipped`, `Error` or `Manual` instead of a pass, plus the scoring formula. |
| 4 | **03 · Remediation + safety gates (low level)** | Plan → rehearse → sign → write → verify → roll back, as six phases with their real branch points (licence gate, approval gate, maintenance window, snapshot-hash check), and the ten-gate safety model beside it with the option that implements each gate. |
| 5 | **04 · Executors + Simulation mode (low level)** | `IControlExecutor` and its request/result contract; `PowerShellExecutor.ExecuteAsync` step by step (scratch script, env-var secret, hard kill, backwards transcript scan, cleanup); the HTTP descriptor pipeline for Graph/ARM/HTTP; and how `AgTenantEmulator.psm1` serves and mutates `tenant-seed.json`. |
| 6 | **05 · Type map + method signatures** | Domain / Application / Infrastructure / Web, the types in each, their method signatures, the DI composition root, and the inward dependency direction. |
| 7 | **06 · Data model (tables + columns)** | Every table with its columns, the keys that carry a rule (the loader's upsert key, the unique signature key that makes “two distinct approvers” a constraint), and the two lifecycle rules: findings outlive assessments, snapshots are the rollback contract. |
| 8 | **07 · Catalog authoring + workbook import** | The JSON pack an engineer writes, what `CatalogLoader` does with it, the reserved blast-radius parameters, the path/operator/message authoring rules, and the importer's decision tree — including what it deliberately refuses to infer. |
| 9 | **08 · Identity, secrets + audit chain** | Onboarding and least-privilege consent, where a tenant credential is at every moment, the payload-injection defence, role capabilities, and the SHA-256 audit chain entry by entry. |

Page 1 is the one to present. Pages 2–9 are the ones to build from: every box on
page 1 has a corresponding box, method or column further in.

## Opening and editing

* **Web:** [app.diagrams.net](https://app.diagrams.net) → *File ▸ Open from ▸ Device*.
* **Desktop:** [draw.io desktop](https://github.com/jgraph/drawio-desktop/releases).
* **VS Code / Cursor:** the *Draw.io Integration* extension opens `.drawio` files in a tab.
* **Confluence / Jira:** the draw.io app imports the file as-is; each page becomes a selectable diagram.

The file is stored as uncompressed mxGraph XML, so it also diffs and reviews
sensibly in a pull request.

Page 2 is a large canvas (3800 × 3480). Open it and press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>H</kbd>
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
| `page_hld.py` | the high-level page |
| `page_*.py` | one module per page |
| `generate.py` | builds every page into the single `.drawio` file |
| `validate.py` | fails on a duplicate id, an edge pointing at a missing cell, a box outside its parent, two boxes overlapping, or a label taller than its box |
| `export.sh` | renders the PDF and the PNG previews |

`validate.py` is the useful part of the toolchain: draw.io silently refuses to
render a page whose XML references a missing cell, and a label that outgrows its
box is easy to miss in a 60-box diagram.

### Layout conventions on page 2 (the large one)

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
