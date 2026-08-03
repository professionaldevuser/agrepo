"""Page 8 - multi-tenant identity, secret handling and the audit hash chain."""

from __future__ import annotations

import drawio_lib as D


def build() -> D.Page:
    page = D.Page("Identity, secrets + audit chain", width=3080, height=1900)

    page.text("Roles, consent, secret handling and the immutable audit chain",
              40, 18, 1700, 32, D.title(23))
    page.text(
        "One multi-tenant app registration per platform deployment, admin consent per customer tenant, "
        "and a consent list built from the controls that are actually enabled.",
        40, 52, 2000, 40, D.subtitle(12))

    sec = D.edge(D.C_SECRET, dashed=True)
    middle = D.Stack(130, gap=30)
    aud = D.edge(D.C_AUDIT)
    flow = D.edge(D.C_SCAN)

    # ----------------------------------------------------------- onboarding
    onb = page.node("g_onb", "Tenant onboarding &mdash; least privilege by construction",
                    40, 130, 940, 900, D.group("#ffffff", "#6c8ebf", 12))

    page.node("o1", D.card("1 &nbsp;TenantsController.Create(TenantConnectionDto)", [
        "DisplayName, TenantId, ClientId, SecretUri (Key Vault),",
        "TargetLevel (L1 | L2), ExecutionMode (Live | Simulation)",
    ], mono_lines=True, line_size=10), 26, 44, 888, 76, D.box(D.UI, fontsize=11), parent=onb)

    page.node("o2", D.card("2 &nbsp;OnboardingScript(id) builds the consent list", [
        "SELECT DISTINCT a.RequiredScopes",
        "FROM ControlActions a JOIN ControlDefinitions c ON &hellip;",
        "WHERE c.Enabled = 1",
        "<i>&mdash; so disabling a benchmark section shrinks the permission ask,</i>",
        "<i>and the ask is always justified by a control the customer asked for</i>",
    ], mono_lines=True, line_size=10), 26, 150, 888, 110, D.box(D.INFRA, fontsize=11), parent=onb)

    page.node("o3", D.card("3 &nbsp;Admin consent in the customer tenant", [
        "one multi-tenant app registration per platform deployment;",
        "consent granted per customer tenant, scoped to those permissions",
        "Exchange.ManageAsApp and the workload equivalents for PowerShell",
    ], line_size=10), 26, 290, 888, 90, D.box(D.EXT, fontsize=11), parent=onb)

    page.node("o4", D.card("4 &nbsp;Azure Lighthouse delegation for Azure resources", [
        "delegated resource management with a <b>purpose-built role</b> covering",
        "only the resource types the Azure catalog touches &mdash; not Contributor",
    ], line_size=10), 26, 410, 888, 80, D.box(D.EXT, fontsize=11), parent=onb)

    page.node("o5", D.card("5 &nbsp;Credential goes to Key Vault, the URI goes to SQL", [
        "the product database stores only the secret's URI; the value is",
        "injected into the executor process at run time",
    ], line_size=10), 26, 520, 888, 80, D.box(D.INFRA, fontsize=11), parent=onb)

    page.node("o6", D.card("6 &nbsp;ConnectorHealthProbe.ProbeAsync per workload", [
        "reachability and consent probes for Graph, Exchange Online, Teams,",
        "SharePoint and ARM, surfaced on the tenant page and re-run on demand",
        "&rarr; a missing consent appears as one amber connector, not 60 failed controls",
    ], line_size=10), 26, 630, 888, 90, D.box(D.INFRA, fontsize=11), parent=onb)

    page.node("o7", D.card("7 &nbsp;Audit entry: TenantOnboarded", [
        "actor, scopes requested, delegation state &mdash; the first link of this tenant's chain",
    ], line_size=10), 26, 750, 888, 66, D.box(D.EVAL, fontsize=11), parent=onb)

    page.node("o_note", D.card("Deliberate MVP boundary", [
        "<b>Live token acquisition is not wired up.</b> ClientCredentialsTokenProvider throws a clear "
        "error rather than pretending. Registering an <b>Azure.Identity</b>-backed provider is the "
        "switch to Live mode.",
    ], line_size=10), 26, 826, 888, 60, D.note(10), parent=onb)

    for a, b in (("o1", "o2"), ("o2", "o3"), ("o3", "o4"), ("o4", "o5"), ("o5", "o6"), ("o6", "o7")):
        page.edge(a, b, "", flow)

    # ------------------------------------------------------- secret handling
    page.flow_node("secret", D.card("Where a tenant credential is, at every moment", [
        "<b>at rest</b> &nbsp;Azure Key Vault only. The product database holds the URI, never the value.",
        "<b>in the app</b> &nbsp;fetched per execution by KeyVaultSecretProvider, held in a scoped cache, "
        "excluded from logging and from the transcript that goes into the audit trail.",
        "<b>at execution</b> &nbsp;injected as an <b>environment variable on the child pwsh process</b>, so it "
        "never lands in the generated script file &mdash; and the script file is deleted in a finally block.",
        "<b>for HTTP executors</b> &nbsp;exchanged for a short-lived access token by "
        "ClientCredentialsTokenProvider; the token is cached per (tenant, resource) and never persisted.",
        "<b>never</b> &nbsp;in the catalog, in a ControlResult, in a RemediationExecution transcript, or in "
        "the audit payload.",
    ], line_size=11), 1020, middle, 1000, D.box(D.INFRA, fontsize=11))

    page.flow_node("injection", D.card("Payload injection defence &mdash; parameters are the only variable part", [
        "A catalog row is data, and data that is about to become a command is a threat model.",
        "<b>1</b> ParameterRenderer.Render substitutes only <b>{{name}}</b> tokens declared on the action.",
        "<b>2</b> PayloadSanitizer applies a per-runtime <b>allow-list</b>. For PowerShell it drops any value "
        "containing <span style='font-family:Courier New'>; &nbsp;| &nbsp;&amp; &nbsp;a backtick or a newline</span>, "
        "so a tampered catalog row cannot chain a second statement.",
        "<b>3</b> the rendered text is what the approver signs and what runs &mdash; there is no second "
        "rendering pass between approval and execution.",
        "<b>4</b> execution happens in a child process, so even a successful escape has no access to the "
        "web application's memory or its Key Vault client.",
        "<b>5</b> the AI sits <u>inside</u> this boundary: it may choose <b>parameter values</b> for a control's "
        "published payload, and its plan is rejected if the rendered command does not match that payload's shape. "
        "It never receives a credential and never calls a connector.",
    ], line_size=11), 1020, middle, 1000, D.box(D.GATE, fontsize=11))

    page.flow_node("rbac", D.card("Two roles, and what each one may do", [
        "<b>Admin</b> &nbsp;start the connector and trigger consent, confirm the control scope, "
        "<b>run the assessment</b> (on demand or on a schedule), read every result and its evidence, request "
        "<b>advisory</b> or <b>agentic</b> remediation, accept or defer an advisory, generate and download reports.",
        "<b>Approver</b> &nbsp;everything an Admin can read, plus the one thing an Admin cannot do: "
        "<b>sign an agentic change</b> or order a rollback. Two <u>distinct</u> Approver identities are needed for a "
        "critical or destructive change.",
        "<hr size='1'/>Two constraints make this real rather than a convention: the signer identity in an "
        "ApprovalSignature is the authenticated identity with (RequestId, ApproverId) unique in the database, and "
        "the Admin who requested a task is refused as its approver even when the same person holds both roles.",
    ], line_size=11), 1020, middle, 1000, D.box(D.UI, fontsize=11))

    page.flow_node("nfr", D.card("Non-functional requirements and the design response", [
        "<b>Baseline scan under 15 minutes</b> &nbsp;bounded-concurrency fan-out; per-action timeouts; the "
        "scan runs on a hosted worker so the request returns immediately and the UI polls.",
        "<b>Token security</b> &nbsp;Key Vault only; never persisted in the product database; injected per "
        "child process; PowerShell parameters pass through an allow-list so a tampered catalog row cannot "
        "chain a second statement.",
        "<b>Immutable audit</b> &nbsp;SHA-256 hash chain over every entry; VerifyChainAsync reports the first "
        "broken link; production mirrors the same records into Purview.",
        "<b>Rollback reliability</b> &nbsp;snapshot captured immediately before the write, hash-verified before "
        "restore, replayed through the same executor that made the change; controls with no rollback payload "
        "are marked non-reversible in the preview instead of failing at rollback time.",
        "<b>Zero unplanned downtime</b> &nbsp;dry run, blast-radius preview, approval gates, maintenance "
        "windows, and per-task isolation so one failure in a wave does not abort the rest.",
    ], line_size=11), 1020, middle, 1000, D.box(D.NEUTRAL, fontsize=11))

    # ------------------------------------------------------------ hash chain
    chain = page.node("g_chain", "AuditLogService &mdash; the hash chain, entry by entry",
                      2060, 130, 980, 820, D.group("#ffffff", "#9673a6", 12))

    y = 44
    entries = [
        ("Sequence 41", "AssessmentCompleted", "posture 62.4, 18 fails, 3 errors", "#f6f2fb"),
        ("Sequence 42", "PlanCreated", "task 9c1&hellip;, ImpactTier = High, 2 signatures required", "#f6f2fb"),
        ("Sequence 43", "DryRunCompleted", "-WhatIf output attached", "#f6f2fb"),
        ("Sequence 44", "ApprovalSigned", "approver alice@&hellip;  (1 of 2)", "#f6f2fb"),
        ("Sequence 45", "ApprovalSigned", "approver bob@&hellip;  (2 of 2) &mdash; distinct identity enforced", "#f6f2fb"),
        ("Sequence 46", "SnapshotCaptured", "Sha256 = 7b12&hellip;e4", "#eef8ec"),
        ("Sequence 47", "RemediationExecuted", "rendered script + transcript, DurationMs 812", "#eef8ec"),
        ("Sequence 48", "AssessmentCompleted", "verification re-scan: control now Pass &rarr; Verified", "#eef8ec"),
    ]
    prev = None
    for index, (seq, action, detail, fill) in enumerate(entries):
        ident = f"ch{index}"
        page.node(ident, D.card(f"{seq} &nbsp;&bull;&nbsp; {action}", [
            detail,
            "PreviousHash = Hash of the entry above &nbsp;|&nbsp; Hash = SHA256(PreviousHash + canonical(entry))",
        ], line_size=9), 26, y, 928, 62,
            D.box((fill, "#9673a6"), fontsize=11), parent=chain)
        if prev:
            page.edge(prev, ident, "", D.edge("#7b4fa8", width=1.4))
        prev = ident
        y += 74

    page.node("chain_verify", D.card("VerifyChainAsync()", [
        "walks the chain in Sequence order and recomputes each hash; returns the "
        "<b>first broken link</b> (Sequence + Id) rather than a boolean, so an auditor can see exactly "
        "where the record stops being trustworthy.",
        "There is no update or delete path on AuditLogEntries in the DbContext, so breaking a link "
        "requires database-level access &mdash; and then the mirror in Purview still disagrees.",
    ], line_size=10), 26, y + 6, 928, 120, D.box(D.EVAL, fontsize=11), parent=chain)

    page.node("mirror", D.card("PurviewAuditMirror.MirrorAsync(entry)", [
        "Production mirrors the same records into the customer's own Purview audit log, so the evidence "
        "outlives the platform and can be reconciled by someone who does not trust the platform.",
        "A failed mirror is itself an audit event (<b>MirrorFailed</b>) &mdash; a silent gap in the mirror "
        "would be worse than a visible failure.",
    ], line_size=11), 2060, 980, 980, 150, D.box(D.EVAL, fontsize=11))

    page.node("loop_note", D.card("Why this closes the loop", [
        "Traditional GRC tooling stops at a report. AG ONE Safe closes the loop:",
        "<b>tenant onboarding &rarr; CIS baseline scan &rarr; gap analysis + roadmap &rarr; agent plan + blast "
        "radius &rarr; human approval &rarr; in-tenant execution &rarr; verification re-scan &rarr; rollback if "
        "needed</b>.",
        "Every step writes to this append-only, hash-chained log, so the compliance evidence is a "
        "by-product of doing the work rather than a separate exercise.",
    ], line_size=11), 2060, 1160, 980, 190, D.box(D.PASS, fontsize=11))

    page.flow_node("std", D.card("Standards mapping", [
        "Baseline: <b>CIS Benchmarks for Microsoft 365 and Azure</b>, mapped to <b>NIST CSF v2</b>.",
        "Every control carries CisCriticalSecurityControl plus NistCsfFunction and NistCsfCategory, so "
        "the same scan produces a CIS report and a NIST CSF coverage view without a second exercise.",
        "Posture is severity-weighted (RiskWeight &times; Severity), so the number moves for reasons a "
        "CISO can defend.",
    ], line_size=11), 1020, middle, 1000, D.box(D.APP, fontsize=11))

    page.edge("o5", "secret", "secret URI stored, value stays in the vault",
              D.edge(D.C_SECRET, dashed=True,
                     extra="exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
                           "entryX=0;entryY=0.5;entryDx=0;entryDy=0;"),
              waypoints=[(1000, 700)])
    page.edge("o7", "ch0", "first link of this tenant's chain",
              D.edge(D.C_AUDIT, dashed=True,
                     extra="exitX=1;exitY=0.5;exitDx=0;exitDy=0;"
                           "entryX=0;entryY=0.5;entryDx=0;entryDy=0;"),
              waypoints=[(1000, 1250), (2040, 1250)])

    return page
