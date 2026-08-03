"""Page 7 - catalog authoring, pack loading and workbook import, low level."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("Catalog authoring + workbook import", width=3200, height=2100)

    page.text("The control library &mdash; 117 controls, held once, reused by every tenant",
              40, 18, 1800, 32, D.title(23))
    page.text(
        "<i>If you find yourself writing C# to support a control, the framework is missing an operator or a control type &mdash; "
        "extend that instead.</i> Left: the pack an engineer authors and how the loader lands it in the SAFE database. "
        "Middle: importing the customer's workbook as inventory. Right: the authoring rules. "
        "Controls are onboarded manually today; the format is designed so that can be automated later without a schema change.",
        40, 52, 2200, 44, D.subtitle(12))

    cat = D.edge(D.C_CATALOG)
    left, mid, right = D.Stack(130, gap=30), D.Stack(130, gap=30), D.Stack(130, gap=30)
    ok = D.edge("#2d7d33")
    bad = D.edge("#b85450")

    # ------------------------------------------------------- authoring format
    page.flow_node("pack", D.card("App_Data/catalog/&lt;section&gt;.json &mdash; one file per benchmark section, reviewable in a PR", [
        "<span style='font-family:Courier New'>{</span>",
        "<span style='font-family:Courier New'>&nbsp; \"framework\": \"CIS\", \"provider\": \"Microsoft365\",</span>",
        "<span style='font-family:Courier New'>&nbsp; \"version\": \"CIS Microsoft 365 Foundations Benchmark v4.0.0\",</span>",
        "<span style='font-family:Courier New'>&nbsp; \"controls\": [ {</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"reference\": \"6.1.1\", \"category\": \"Email &amp; collaboration\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"executionType\": \"PowerShell\", \"minimumTier\": \"Tier1\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"title\": \"Ensure 'AuditDisabled' organizationally is set to 'False'\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"description\": \"&hellip;\", \"rationale\": \"&hellip;\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"level\": \"L1\", \"severity\": \"Critical\", \"userImpact\": \"No Impact\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"cisControl\": \"CIS Control 8: Audit Log Management\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"mappings\": [ { \"framework\": \"NIST_CSF_2\", \"function\": \"Detect\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"reference\": \"DE.AE-03\" } ],&nbsp;&nbsp;// many mappings per control</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"riskWeight\": 10, \"effortWeight\": 1,</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"auditProcedure\": \"Get-OrganizationConfig | Format-List AuditDisabled\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"remediationProcedure\": \"Set-OrganizationConfig -AuditDisabled $false\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"audit\": { \"executor\": \"PowerShell\", \"module\": \"ExchangeOnline\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"scopes\": \"Exchange.ManageAsApp\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"payload\": \"Get-OrganizationConfig | Select-Object AuditDisabled | ConvertTo-Json -Compress\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"assertions\": [ { \"path\": \"AuditDisabled\", \"operator\": \"IsFalse\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"failure\": \"Organisation-wide mailbox auditing is disabled (AuditDisabled is {actual}); &hellip;\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"hint\": \"Run Set-OrganizationConfig -AuditDisabled $false.\" } ] },</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"remediation\": { \"executor\": \"PowerShell\", \"module\": \"ExchangeOnline\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"parameters\": { \"impactScope\": \"tenant\", \"estimatedSeconds\": \"20\" },</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; \"payload\": \"Set-OrganizationConfig -AuditDisabled $false &hellip;\" },</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"rollback\": { \"payload\": \"Set-OrganizationConfig -AuditDisabled {{AuditDisabled}} &hellip;\" },</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; \"emulatorState\": { \"Get-OrganizationConfig\": { \"AuditDisabled\": true } }</span>",
        "<span style='font-family:Courier New'>&nbsp; } ] }</span>",
    ], line_size=10), 40, left, 1180, D.box(D.INFRA, fontsize=11))

    page.flow_node("loader", D.card("ControlLibraryLoader.LoadPacksAsync(path, ct)", [
        "<b>1</b> read every pack under App_Data/catalog/ &mdash; <b>117 controls today</b>",
        "<b>2</b> for each control: upsert on <b>(framework, controlReference)</b> &mdash; which makes "
        "re-running it after a revision safe and preserves findings history",
        "<b>2a</b> resolve the <b>category</b>, the <b>execution type</b> and the <b>minimum tier</b>, and replace the "
        "control's framework mappings (CIS, NIST CSF 2, and whatever comes next)",
        "<b>3</b> replace the control's actions (Audit / Remediate / Rollback / Snapshot) and their "
        "assertion rules",
        "<b>4</b> EmulatorSeedMerger.Merge(control.emulatorState) &rarr; deep-merge into "
        "App_Data/emulator/tenant-seed.json, so several controls can read the same cmdlet without "
        "clobbering each other's fields",
        "<b>5</b> audit entry <b>CatalogLoaded</b> with the counts",
        "&rarr; CatalogLoadReport { Inserted, Updated, Unchanged, Errors[] }",
    ], line_size=10), 40, left, 1180, D.box(D.INFRA, fontsize=11))

    page.flow_node("sql", D.card("&hellip; and it is now rows in the shared library", [
        "<b>ControlDefinitions</b> &mdash; metadata, verbatim audit / remediation text, category, "
        "execution type, minimum tier",
        "<b>ControlActions</b> &mdash; the runtime, module or MCP tool, payload, parameters, assertion logic",
        "<b>AssertionRules</b> &mdash; path, operator, expected, failure message, hint",
        "<b>ControlFrameworkMappings</b> &mdash; CIS and NIST references, many per control",
        "<hr size='1'/>The library is <b>global</b>: one copy serves every tenant, and a tenant's scope is the "
        "intersection of its tier and its exclusions. Adding the 118th control, or the 600th, is an <b>insert</b>.",
    ], line_size=10), 40, left, 1180, D.box(D.APP, fontsize=11))

    page.flow_node("params", D.card("Reserved parameter names read by the blast-radius analyzer", [
        "<b>impactScope</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;tenant | users | resources | policies &mdash; which counter the impacted objects land in",
        "<b>impactPath</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;JSON path into the audit evidence listing the affected objects",
        "<b>impactNamePath</b>, <b>impactValuePath</b>&nbsp;&nbsp;which property of each object is its name and its current value",
        "<b>impactObjectType</b>&nbsp;label for the preview table, e.g. \"Storage account\"",
        "<b>proposedValue</b>&nbsp;&nbsp;&nbsp;what the objects will become",
        "<b>reversible</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;false marks the change non-reversible and warns the approver up front",
        "<b>estimatedSeconds</b>&nbsp;feeds maintenance-window planning",
        "<hr size='1'/>Tokens use <b>{{name}}</b> and are substituted before <u>both</u> preview and execution, so the script an "
        "approver reads is byte-for-byte the script the agent runs. Values are sanitised for the target runtime: for "
        "PowerShell an allow-list drops anything that could chain a second statement "
        "(<span style='font-family:Courier New'>; &nbsp;| &nbsp;&amp; &nbsp;a backtick, a newline</span>), so a tampered catalog row cannot become remote code execution.",
    ], line_size=10), 40, left, 1180, D.box(D.APP, fontsize=11))

    page.flow_node("addctl", D.card("Adding a control &mdash; the whole procedure", [
        "<b>1</b> add the entry to the right pack under App_Data/catalog/",
        "<b>2</b> add its <b>emulatorState</b> fixture so it is demonstrable and testable offline",
        "<b>3</b> restart, or POST the pack through the catalog loader &mdash; the upsert is idempotent",
        "<b>4</b> run a scan and check the control on the assessment detail page: the outcome, the "
        "rendered failure reason, and the exact command that ran",
        "<b>5</b> if it is remediable: plan it, dry-run it, execute it, and confirm the verification "
        "re-scan flips it to <b>Verified</b>. Then roll it back and confirm it returns to <b>Open</b>.",
        "<hr size='1'/><b>Step 5 is the acceptance test for a control.</b> A control is not done until "
        "its verification and its rollback have both been observed.",
    ], line_size=10), 40, left, 1180, D.box(D.PASS, fontsize=11))

    page.edge("pack", "loader", "POST /Catalog/LoadPacks, or on start-up", cat)
    page.edge("loader", "sql", "upsert", cat)
    page.edge("sql", "params", "", D.edge("#9aa4ae", dashed=True))

    # ------------------------------------------------------- workbook import
    ix = 1280
    page.flow_node("xlsx", D.card("Customer CIS workbook (.xlsx)", [
        "Columns, matched <u>by name</u> so order does not matter:",
        "Vendor Reference &bull; Level &bull; Title &bull; Audit by &bull; Remediation &bull;",
        "User impact &bull; CIS Critical Security Control &bull; NIST CSF Core Area",
    ], line_size=10), ix, mid, 900, D.document(D.DATA, 11))

    page.flow_node("imp", D.card("WorkbookImporter.ImportAsync(stream, benchmark, ct)", [
        "Catalog &rarr; Import workbook, or POST /Catalog/ImportWorkbook(IFormFile)",
    ], line_size=10), ix, mid, 900, D.box(D.INFRA, fontsize=11))

    page.flow_node("d_map", D.card("map the columns straight across", [
        "Vendor Reference &rarr; VendorReference &bull; Level &rarr; Level (L1 | L2) &bull; Title &rarr; Title",
        "Audit by &rarr; <b>AuditProcedure</b> (verbatim) <u>and</u> the Audit action's Payload (executable)",
        "Remediation &rarr; <b>RemediationProcedure</b> (verbatim) <u>and</u> the Remediate action's Payload",
        "User impact &rarr; UserImpact &mdash; feeds the blast-radius preview and the impact tier",
        "CIS Critical Security Control &rarr; CisCriticalSecurityControl",
        "NIST CSF Core Area &rarr; NistCsfFunction + NistCsfCategory",
    ], line_size=10), ix, mid, 900, D.box(D.APP, fontsize=11))

    page.flow_node("d_pipe", "does the \"Audit by\" cell contain exactly <b>one read-only pipeline</b> ?",
                   ix, mid, 900, D.decision(11))

    page.flow_node("promote", D.card("promote it into a runnable Audit action", [
        "&#8226; rewrite a trailing <span style='font-family:Courier New'>| fl</span> into "
        "<span style='font-family:Courier New'>| Select-Object</span> &mdash; Format-* emits formatting records "
        "that do not serialise to useful JSON",
        "&#8226; append <span style='font-family:Courier New'>| ConvertTo-Json</span>",
        "&#8226; executor = PowerShell, module inferred from the cmdlet prefix",
    ], line_size=10), ix, mid, 900, D.box(D.PASS, fontsize=11))

    page.flow_node("manual", D.card("leave it as a manual control", [
        "multi-step, portal-only or ambiguous procedures stay manual: the verbatim text is kept, the "
        "control appears in the roadmap as human work, and the scan reports <b>Manual</b> rather than a "
        "guess",
    ], line_size=10), ix, mid, 900, D.box(D.WARN, fontsize=11))

    page.flow_node("upsert2", D.card("upsert on (benchmark, vendorReference), preserving findings history",
                                [
                                    "the same key the JSON loader uses, so an import and a curated pack can describe the "
                                    "same control without fighting each other",
                                ], line_size=10), ix, mid, 900, D.box(D.INFRA, fontsize=11))

    page.flow_node("report", D.card("ImportReport", [
        "Inserted / Updated counts, per-sheet errors, and &mdash; the important list &mdash;",
        "<b>exactly which controls are waiting on assertion rules</b>",
    ], line_size=10), ix, mid, 900, D.box(D.APP, fontsize=11))

    page.flow_node("wont", D.card("What the importer deliberately does <u>not</u> do", [
        "<b>&#10007; Invent assertion rules.</b> A control returns a verdict only once an engineer has "
        "written the rules that define pass and fail. The import report lists exactly which controls are "
        "waiting on that, and until then they appear as manual work in the roadmap rather than as silent "
        "passes.",
        "<b>&#10007; Import remediation as executable.</b> A remediation payload writes to a customer "
        "tenant. That is not something to infer from a spreadsheet cell.",
        "<hr size='1'/>So the import gets the inventory, the metadata and the NIST mapping in one pass; "
        "turning a control into an agentic fix is a deliberate engineering step per control.",
    ], line_size=10), ix, mid, 900, D.box(D.FAILC, fontsize=11))

    page.flow_node("mvp", D.card("Where the 117 come from, and how they grow", [
        "<b>117 controls</b> form the first library: CIS-aligned, NIST-mapped, categorised, and each one bound to a "
        "runtime (PowerShell, Graph API or MCP).",
        "Each control is authored once and reused by every customer, so the cost is per control, not per customer.",
        "<b>Manual onboarding first, automation later.</b> The pack format, the upsert key and the mapping table are "
        "already shaped for a generated pack &mdash; a future importer or vendor feed can write the same rows without "
        "a schema change.",
        "Growth without a release: a new category, an expanded NIST mapping, a new provider through MCP, or a "
        "customer-specific control are all data changes.",
    ], line_size=10), ix, mid, 900, D.box(D.INFRA, fontsize=11))

    for a, b in (("xlsx", "imp"), ("imp", "d_map"), ("d_map", "d_pipe")):
        page.edge(a, b, "", cat)
    page.edge("d_pipe", "promote", "yes", ok)
    side = "exitX=1;exitY=0.5;exitDx=0;exitDy=0;entryX=1;entryY=0.5;entryDx=0;entryDy=0;"
    back = "exitX=0;exitY=0.5;exitDx=0;exitDy=0;entryX=0;entryY=0.5;entryDx=0;entryDy=0;"
    page.edge("d_pipe", "manual", "no", D.edge("#b85450", extra=side))
    page.edge("promote", "upsert2", "", D.edge(D.C_CATALOG, extra=back))
    page.edge("manual", "upsert2", "", cat)
    page.edge("upsert2", "report", "", cat)
    page.edge("report", "wont", "", D.edge("#9aa4ae", dashed=True))

    # -------------------------------------------------------------- path help
    page.flow_node("paths", D.card("Assertion path syntax &mdash; deliberately smaller than JSONPath", [
        "<i>(empty)</i>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;the document root",
        "AuditDisabled&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;a property, matched case-insensitively",
        "defaultUserRolePermissions.allowedToCreateApps&nbsp;&nbsp;nested walk",
        "value[0].state&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;array index then property",
        "value[*].properties.httpsOnly&nbsp;&nbsp;&nbsp;that property across every element &mdash; a projection",
        "[*].AuditEnabled&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;projection over a root-level array",
        "<hr size='1'/>A single object that PowerShell rendered as a one-item array is transparently "
        "unwrapped, so an author never has to write two paths for the same check.",
        "A missing path <u>fails</u> every value comparison. Silently passing a control because the tenant "
        "did not return the property you expected is the worst possible failure mode for a compliance tool.",
    ], mono_lines=False, line_size=10), 2220, right, 940, D.box(D.EVAL, fontsize=11))

    page.flow_node("msg", D.card("Failure messages &mdash; write them for a CISO", [
        "Placeholders: <b>{actual} {expected} {secondary} {path} {count}</b>",
        "<hr size='1'/><b>Good</b> &nbsp;\"Organisation-wide mailbox auditing is disabled (AuditDisabled "
        "is {actual}); no mailbox activity is being recorded.\"",
        "<b>Poor</b> &nbsp;\"Assertion failed on AuditDisabled.\"",
        "<hr size='1'/>The <b>hint</b> is the \"what needs to be done\" column in gap analysis. Make it the "
        "concrete action, not a restatement of the failure.",
    ], line_size=10), 2220, right, 940, D.box(D.EVAL, fontsize=11))

    page.flow_node("agg", D.card("Aggregate in the script, assert on one value", [
        "<span style='font-family:Courier New'>$shared = @(Get-EXOMailbox | Where-Object { $_.RecipientTypeDetails -eq 'SharedMailbox' })</span>",
        "<span style='font-family:Courier New'>$users&nbsp; = @(Get-MgUser)</span>",
        "<span style='font-family:Courier New'>$enabled = @($shared | Where-Object { $upn = $_.UserPrincipalName</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; ($users | Where-Object { $_.UserPrincipalName -eq $upn -and $_.AccountEnabled -eq $true }) })</span>",
        "<span style='font-family:Courier New'>[pscustomobject]@{</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; SharedMailboxCount&nbsp;&nbsp;&nbsp;&nbsp; = $shared.Count</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;&nbsp; SignInEnabledMailboxes = @($enabled | ForEach-Object { $_.UserPrincipalName })</span>",
        "<span style='font-family:Courier New'>} | ConvertTo-Json -Depth 5 -Compress</span>",
        "<hr size='1'/>Now the assertion is a simple statement about one value: "
        "<span style='font-family:Courier New'>SignInEnabledMailboxes &nbsp;IsEmpty</span>.",
    ], line_size=10), 2220, right, 940, D.box(D.EXEC, fontsize=11))

    page.flow_node("rollback_rule", D.card("Rollback authoring rule", [
        "Rollback payloads reference the <u>snapshot's</u> captured values by name:",
        "<span style='font-family:Courier New'>Set-CsTeamsClientConfiguration -Identity Global -AllowDropBox {{AllowDropBox}} -AllowBox {{AllowBox}}</span>",
        "The snapshot is the audit action's own output, so its top-level properties are exactly the names "
        "available as tokens. <b>This is why audit payloads for reversible controls should return a flat "
        "object of the settings the fix changes.</b>",
        "Where a control's state is a list rather than a set of scalars, <b>omit the rollback action</b>: "
        "the preview then marks the change non-reversible and warns the approver, which is honest, rather "
        "than failing at rollback time when it matters.",
    ], line_size=10), 2220, right, 940, D.box(D.WARN, fontsize=11))

    page.flow_node("emu_rule", D.card("emulatorState &mdash; the control's Simulation fixture", [
        "<span style='font-family:Courier New'>\"emulatorState\": { \"Get-OrganizationConfig\": { \"AuditDisabled\": true } }</span>",
        "The loader deep-merges every control's block into App_Data/emulator/tenant-seed.json, so several "
        "controls can read the same cmdlet without clobbering each other's fields, and a control and its "
        "demo data stay in one place.",
        "It is what makes step 5 of \"adding a control\" runnable in CI with no tenant.",
    ], line_size=10), 2220, right, 940, D.box(D.PASS, fontsize=11))

    page.flow_node("ops", D.card("Operators available to an author (extend here, not in C# per control)", [
        "Equals / NotEquals &bull; AllEqual / AnyEqual &bull; IsTrue / IsFalse &bull; Contains / NotContains",
        "GreaterThan / GreaterThanOrEqual / LessThan / LessThanOrEqual &bull; Between",
        "IsEmpty / IsNotEmpty &bull; Regex (2-second timeout)",
        "CountEquals / CountGreaterThanOrEqual / CountLessThanOrEqual / CountBetween",
        "Exists / NotExists&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<b>AssertionLogic</b> on the action is All (default) or Any",
    ], line_size=10), 2220, right, 940, D.box(D.EVAL, fontsize=11))

    return page
