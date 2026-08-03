"""Page 4 - executor internals, dry-run rules and Simulation mode."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("Executors + Simulation mode (low level)", width=3120, height=2000)

    page.text("Executors &mdash; the only code that touches a customer tenant",
              40, 18, 1700, 32, D.title(23))
    page.text(
        "<b>IControlExecutor</b> is the extension point: <i>Supporting a new runtime &mdash; Azure CLI, Kusto, an HTTP API on a "
        "partner product &mdash; is one class implementing IControlExecutor plus one DI registration.</i> "
        "Neither the scan engine, the remediation pipeline, the safety gates nor the UI changes.",
        40, 52, 2100, 44, D.subtitle(12))

    step = D.edge("#b85450")

    # -------------------------------------------------------------- contract
    page.node("iface", D.card("interface IControlExecutor", [
        "ExecutorType ExecutorType { get; }",
        "Task&lt;bool&gt; IsAvailableAsync(CancellationToken ct = default);",
        "Task&lt;ExecutionResult&gt; ExecuteAsync(ExecutionRequest request);",
    ], sub="AgOneSafe.Application / Abstractions", mono_lines=True, line_size=11),
        40, 130, 700, 110, D.box(D.APP, fontsize=12))

    page.node("req", D.card("record ExecutionRequest", [
        "TenantConnection Tenant&nbsp;&nbsp;&nbsp;&nbsp;<i>// includes ExecutionMode + secret URI</i>",
        "ControlAction Action&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// Audit | Remediate | Rollback | Snapshot</i>",
        "string Payload&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// already rendered and sanitised</i>",
        "IDictionary&lt;string,string&gt; Parameters",
        "ExecutionMode Mode&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// Live | Simulation</i>",
        "bool DryRun",
        "int TimeoutSeconds&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// AgentPolicyOptions.DefaultActionTimeoutSeconds</i>",
        "string? Module&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// ExchangeOnline | Teams | SharePoint | Graph</i>",
        "string? RequiredScopes&nbsp;&nbsp;<i>// feeds the least-privilege consent list</i>",
    ], mono_lines=True, line_size=10), 40, 270, 700, 175, D.box(D.APP, fontsize=11))

    page.node("res", D.card("record ExecutionResult", [
        "bool Success",
        "string? Json&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<i>// what the assertions run against</i>",
        "string Transcript&nbsp;<i>// what the auditor reads; the exact command + output</i>",
        "int DurationMs",
        "int? ExitCode",
        "string? Error",
    ], mono_lines=True, line_size=10), 40, 475, 700, 130, D.box(D.APP, fontsize=11))

    page.node("newexec", D.card("Adding a runtime &mdash; the whole checklist", [
        "1 add a value to <b>ExecutorType</b>",
        "2 write one class implementing <b>IControlExecutor</b>",
        "3 register it: <span style='font-family:Courier New'>services.AddScoped&lt;IControlExecutor, KustoExecutor&gt;()</span>",
        "4 teach it the Simulation branch (read state / merge writes)",
        "5 author controls that name it &mdash; a SQL insert, not a code change",
        "<hr size='1'/>Nothing in AssessmentService, RemediationService, the gates, the",
        "assertion engine or the UI is touched.",
    ], line_size=11), 40, 640, 700, 175, D.note(11))

    page.node("avail", D.card("IsAvailableAsync(ct) &mdash; used by ConnectorHealthProbe", [
        "PowerShell &rarr; is <b>pwsh</b> on PATH, and does the workload module import?",
        "Graph / ARM &rarr; can a token be acquired, and does a cheap read return 200?",
        "Manual &rarr; always true",
        "The result becomes a <b>ConnectorHealthCheck</b> row on the tenant page, so a",
        "missing consent shows up as an amber connector rather than 60 failed controls.",
    ], line_size=11), 40, 840, 700, 150, D.box(D.INFRA, fontsize=11))

    page.edge("iface", "req", "", D.edge("#9aa4ae", dashed=True))
    page.edge("req", "res", "", D.edge("#9aa4ae", dashed=True))

    # ---------------------------------------------------- PowerShell details
    ps = page.node("g_ps", "PowerShellExecutor.ExecuteAsync(request) &mdash; out of process, by design",
                   790, 130, 760, 1160, D.group("#ffffff", "#b85450", 12))

    ps_steps = [
        ("p1", "1 &nbsp;payload = ParameterRenderer.Render(action.Payload, parameters)", [
            "{{token}} &rarr; value, then the PowerShell allow-list drops any value",
            "containing ; &nbsp;| &nbsp;&amp; &nbsp;` or a newline, so a tampered catalog row",
            "cannot chain a second statement",
        ]),
        ("p2", "2 &nbsp;write a scratch <b>.ps1</b> into a temp directory", [
            "the script text is exactly what the approver saw in the preview",
        ]),
        ("p3", "3 &nbsp;secret = KeyVaultSecretProvider.GetSecretAsync(tenant.SecretUri)", [
            "injected as an <u>environment variable</u> on the child process,",
            "so it never lands in the generated script file or the transcript",
        ]),
        ("p4", "4 &nbsp;Process.Start(\"pwsh\", \"-NoProfile -NonInteractive -File &lt;script&gt;\")", [
            "redirected stdout + stderr; the parent never evaluates the payload",
        ]),
        ("p5", "5 &nbsp;connect the workload session for request.Module", [
            "Connect-ExchangeOnline / Connect-MicrosoftTeams / Connect-SPOService",
            "app-only, certificate or secret, per tenant",
        ]),
        ("p6", "6 &nbsp;await exit, or hard-kill on TimeoutSeconds", [
            "Kill(entireProcessTree: true) &mdash; the process boundary is the natural",
            "place to enforce a timeout, and a runaway payload cannot take the",
            "web application down with it",
        ]),
        ("p7", "7 &nbsp;scan the transcript <u>backwards</u> for the trailing JSON document", [
            "so Write-Host diagnostics above the JSON are fine",
            "no JSON found &rarr; ExecutionResult.Success = false &rarr; Outcome.Error",
        ]),
        ("p8", "8 &nbsp;finally: delete the scratch script", [
            "even on timeout or exception",
        ]),
    ]
    y = 44
    for ident, head, lines in ps_steps:
        h = 40 + 14 * len(lines) + 16
        page.node(ident, D.card(head, lines, mono_lines=True, line_size=10),
                  30, y, 700, h, D.box(D.EXEC, fontsize=11), parent=ps)
        y += h + 18
    for a, b in zip([s[0] for s in ps_steps], [s[0] for s in ps_steps][1:]):
        page.edge(a, b, "", step)

    page.node("p_dry", D.card("DryRun on PowerShell", [
        "&#8226; a <span style='font-family:Courier New'>-WhatIf</span> variant is used where the catalog publishes one",
        "&#8226; otherwise the <b>rendered payload is returned as a preview</b> &mdash; the rehearsal",
        "&nbsp;&nbsp; never guesses at a &quot;safe subset&quot; of somebody else's script",
    ], line_size=10), 30, y, 700, 84, D.note(10), parent=ps)

    page.node("p_authoring", D.card("Payload authoring contract", [
        "Emit JSON as the last thing the payload writes:",
        "<span style='font-family:Courier New'>Get-CsTeamsClientConfiguration | Select-Object AllowDropBox, AllowBox | ConvertTo-Json -Compress</span>",
        "Use <b>Select-Object</b>, never <b>Format-List / fl</b> &mdash; Format-* emits formatting records that do "
        "not serialise to useful JSON. This is the single most common authoring mistake, and the Excel "
        "importer rewrites a trailing <span style='font-family:Courier New'>| fl</span> for exactly this reason.",
        "Aggregate in the script when the verdict depends on a set, so the assertion stays a simple "
        "statement about one value.",
    ], line_size=10), 790, 1320, 760, 190, D.box(D.WARN, fontsize=11))

    # -------------------------------------------------- descriptor executors
    hx = 1600
    page.node("desc", D.card("Microsoft Graph / Azure Resource Manager / HTTP &mdash; the payload is a request descriptor", [
        "<span style='font-family:Courier New'>{ \"method\": \"GET\", \"path\": \"/v1.0/policies/authorizationPolicy\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;\"emulatorKey\": \"graph:authorizationPolicy\", \"select\": \"value\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;\"body\": { \"defaultUserRolePermissions\": { \"allowedToCreateApps\": false } } }</span>",
        "<hr size='1'/>",
        "<b>method</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;GET / HEAD are reads; anything else is a write and is refused during a dry run",
        "<b>path</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;appended to the executor's base address",
        "<b>emulatorKey</b> state key used in Simulation mode; defaults to the path with / replaced by :",
        "<b>select</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;property to unwrap before assertions run, e.g. <i>value</i> for a Graph collection",
        "<b>body</b>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;request body; in Simulation mode an object body is merged into the stored state",
    ], line_size=10), hx, 130, 800, 230, D.box(D.EXEC, fontsize=11))

    steps2 = [
        ("h1", "1 &nbsp;parse the descriptor", ["unknown fields are rejected, not ignored"]),
        ("h2", "2 &nbsp;token = ITokenProvider.GetTokenAsync(tenantId, resource)", [
            "graph.microsoft.com &bull; management.azure.com &bull; partner resource",
            "client credentials; admin consent per customer tenant",
        ]),
        ("h3", "3 &nbsp;DryRun guard", [
            "method is a write and DryRun is true &rarr; refuse, return the rendered request",
        ]),
        ("h4", "4 &nbsp;send with the per-action timeout", [
            "retry on 429 honouring Retry-After; $skipToken paging for collections",
        ]),
        ("h5", "5 &nbsp;unwrap <b>select</b>, then hand the JSON back", [
            "ExecutionResult.Json &rarr; AssertionEvaluator; the raw response is the transcript",
        ]),
    ]
    y = 380
    for ident, head, lines in steps2:
        h = 38 + 14 * len(lines) + 16
        page.node(ident, D.card(head, lines, mono_lines=True, line_size=10),
                  hx, y, 800, h, D.box(D.EXEC, fontsize=11))
        y += h + 16
    for a, b in zip([s[0] for s in steps2], [s[0] for s in steps2][1:]):
        page.edge(a, b, "", step)

    page.node("arg", D.card("AzureResourceGraphExecutor", [
        "POST /providers/Microsoft.ResourceGraph/resources with a KQL query,",
        "so one control can assert across every storage account, NSG or key",
        "vault in the tenant at once &mdash; then a projection does the verdict:",
        "<span style='font-family:Courier New'>value[*].properties.supportsHttpsTrafficOnly &nbsp;AllEqual &nbsp;true</span>",
    ], line_size=10), hx, y + 10, 800, 110, D.box(D.EXEC, fontsize=11))

    page.node("mcp", D.card("McpExecutor &mdash; ControlType.Mcp", [
        "payload = <span style='font-family:Courier New'>{ \"server\": \"m365-admin\", \"tool\": \"get_sharing_policy\",</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;\"arguments\": { \"scope\": \"tenant\" }, \"emulatorKey\": \"mcp:sharing\" }</span>",
        "<b>1</b> resolve the server from configuration (URL + auth, per tenant where needed)",
        "<b>2</b> list the server's tools once per run and cache the schema",
        "<b>3</b> reject any argument that is not in the tool's schema, and any tool the control does "
        "not name &mdash; the catalog decides what may be called, not the model",
        "<b>4</b> read-only tools are allowed during a rehearsal; a state-changing tool call is "
        "refused until the task is approved",
        "<b>5</b> the tool result is JSON, so the same assertion rules apply unchanged",
        "<hr size='1'/>This is the extension point that matters for future providers: anything that "
        "exposes an MCP endpoint becomes a control with no new platform code.",
    ], line_size=10), hx, y + 140, 800, 0, D.box(D.EXEC, fontsize=11))
    y = page.bottom_of("mcp") - 140 + 30

    page.node("manual", D.card("ManualExecutor &mdash; the honest option", [
        "Payload is the verbatim CIS instruction, including portal click-paths. It returns "
        "<b>Outcome.Manual</b>, which keeps the control in the roadmap as human work "
        "<u>instead of silently passing it</u>. Manual controls are excluded from the score and "
        "reported separately, so a customer can see what is still unautomated.",
    ], line_size=10), hx, y + 140, 800, 130, D.box(D.WARN, fontsize=11))

    # ------------------------------------------------------- simulation mode
    sim = page.node("g_sim", "Simulation mode &mdash; ExecutionMode.Simulation (this is not a stub layer)",
                    hx, y + 290, 800, 620, D.group("#ffffff", "#d79b00", 12))

    page.node("sim1", D.card("AgTenantEmulator.psm1 installs a CommandNotFoundAction handler", [
        "$ExecutionContext.InvokeCommand.CommandNotFoundAction = { &hellip; }",
        "any <b>Verb-Noun</b> that PowerShell cannot resolve is served from the state file",
    ], mono_lines=True, line_size=10), 24, 44, 752, 74, D.box(D.WARN, fontsize=11), parent=sim)

    page.node("sim2", D.card("read verbs &mdash; Get- / Test- / Export-", [
        "return the stored object for that cmdlet key,",
        "so <span style='font-family:Courier New'>Get-OrganizationConfig | Select-Object AuditDisabled</span>",
        "produces real JSON from tenant-seed.json",
    ], line_size=10), 24, 136, 366, 96, D.box(D.PASS), parent=sim)

    page.node("sim3", D.card("write verbs &mdash; Set- / New- / Remove-", [
        "merge their <u>named parameters</u> back into the",
        "stored object, so the state is <b>genuinely mutated</b>",
        "&mdash; not recorded and discarded",
    ], line_size=10), 410, 136, 366, 96, D.box(D.FAILC), parent=sim)

    page.node("sim4", D.card("tenant-seed.json &mdash; deterministic per-tenant state document", [
        "<span style='font-family:Courier New'>{ \"Get-OrganizationConfig\": { \"AuditDisabled\": true },</span>",
        "<span style='font-family:Courier New'>&nbsp;&nbsp;\"graph:authorizationPolicy\": { &hellip; } }</span>",
        "deep-merged from every control's <b>emulatorState</b> block by the catalog loader, so several "
        "controls can read the same cmdlet without clobbering each other's fields &mdash; and a control "
        "and its demo data stay in one place.",
    ], line_size=10), 24, 250, 752, 120, D.document(D.DATA, 11), parent=sim)

    page.node("sim5", D.card("Because the state is genuinely mutated, the whole loop runs with no tenant", [
        "<b>1</b> the scan fails &nbsp;&rarr;&nbsp; <b>2</b> the fix changes the state &nbsp;&rarr;&nbsp; "
        "<b>3</b> the verification re-scan passes &nbsp;&rarr;&nbsp; <b>4</b> the rollback puts the original value back",
        "The real <span style='font-family:Courier New'>Get-CsTenantFederationConfiguration | Select-Object AllowTeamsConsumer | ConvertTo-Json</span> "
        "from the catalog runs unmodified in a real <b>pwsh</b> process and returns real JSON.",
        "<hr size='1'/>This is what makes the pipeline demonstrable in a sales conversation, testable in CI, "
        "and safe to develop against.",
    ], line_size=10), 24, 388, 752, 200, D.box(D.PASS, fontsize=11), parent=sim)

    page.edge("sim1", "sim2", "", step)
    page.edge("sim1", "sim3", "", step)
    page.edge("sim2", "sim4", "", step)
    page.edge("sim3", "sim4", "mutate", step)
    page.edge("sim4", "sim5", "", step)

    # ------------------------------------------------------- executor matrix
    page.node("matrix", D.card("Executor &rarr; payload format &rarr; live behaviour", [
        "<b>PowerShellExecutor</b> &nbsp;&nbsp;PowerShell script text ending in ConvertTo-Json &nbsp;&rarr;&nbsp; "
        "spawns <span style='font-family:Courier New'>pwsh -NoProfile -NonInteractive -File</span>, connects the workload session, hard timeout, deletes the scratch script",
        "<b>MicrosoftGraphExecutor</b> &nbsp;&nbsp;JSON request descriptor &nbsp;&rarr;&nbsp; client-credentials token, HTTP to Graph",
        "<b>McpExecutor</b> &nbsp;&nbsp;{ server, tool, arguments } &nbsp;&rarr;&nbsp; connects to the named MCP server, "
        "discovers its tools, calls the named tool with its declared arguments; an argument outside the tool schema is refused",
        "<b>AzureRestExecutor</b> / <b>AzureResourceGraphExecutor</b> &nbsp;&nbsp;JSON request descriptor &nbsp;&rarr;&nbsp; "
        "token for management.azure.com, HTTP through the Lighthouse delegation",
        "<b>ManualExecutor</b> &nbsp;&nbsp;human instructions &nbsp;&rarr;&nbsp; returns Manual, keeping the control in the roadmap instead of silently passing",
    ], line_size=11), 40, 1040, 700, 250, D.box(D.EXEC, fontsize=11))

    page.node("why", D.card("Why out of process is a security decision, not a style choice", [
        "&#8226; a runaway or hostile payload cannot take the web application down with it",
        "&#8226; the process boundary is a natural place to enforce the timeout (hard kill of the tree)",
        "&#8226; the child process is where the tenant secret is injected as an environment variable, "
        "so it never lands in the generated script file",
        "&#8226; parameters pass through a runtime allow-list, so a tampered catalog row cannot become "
        "remote code execution",
    ], line_size=11), 40, 1320, 700, 190, D.note(11))

    return page
