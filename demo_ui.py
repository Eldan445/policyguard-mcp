DEMO_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PolicyGuard MCP — Deterministic AI Agent Firewall</title>
  <style>
    :root {
      --bg: #070b14;
      --card: #0f172a;
      --border: #1e293b;
      --text: #f8fafc;
      --muted: #94a3b8;
      --accent: #3b82f6;
      --green: #10b981;
      --green-bg: rgba(16, 185, 129, 0.14);
      --red: #ef4444;
      --red-bg: rgba(239, 68, 68, 0.14);
      --amber: #f59e0b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 24px;
      line-height: 1.5;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }
    .container {
      max-width: 1280px;
      width: 100%;
      margin: 0 auto;
    }
    .header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 16px;
      margin-bottom: 16px;
    }
    .brand h1 { font-size: 1.5rem; font-weight: 800; letter-spacing: -0.02em; }
    .brand span { color: var(--accent); }
    .brand p { color: var(--muted); font-size: 0.92rem; }
    .controls { display: flex; gap: 10px; flex-wrap: wrap; }
    button {
      border: 1px solid var(--border);
      background: #1e293b;
      color: var(--text);
      padding: 10px 16px;
      border-radius: 8px;
      font-weight: 600;
      font-size: 0.88rem;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    button:hover:not(:disabled) { border-color: var(--accent); }
    button:disabled { opacity: 0.5; cursor: not-allowed; }
    button.primary {
      background: var(--accent);
      border-color: var(--accent);
      color: #fff;
      box-shadow: 0 0 20px rgba(59, 130, 246, 0.35);
    }
    button.primary:hover:not(:disabled) { opacity: 0.92; }
    button.danger { border-color: rgba(239, 68, 68, 0.5); color: #fca5a5; }

    /* 3-Step Visual Story Tracker */
    .stepper {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-bottom: 16px;
    }
    .step-pill {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 10px 14px;
      font-size: 0.84rem;
      font-weight: 700;
      color: var(--muted);
      display: flex;
      align-items: center;
      justify-content: space-between;
      transition: all 0.2s ease;
    }
    .step-pill.active-red {
      border-color: var(--red);
      background: var(--red-bg);
      color: #fca5a5;
    }
    .step-pill.active-green {
      border-color: var(--green);
      background: var(--green-bg);
      color: #6ee7b7;
    }

    .timeline {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px 18px;
      margin-bottom: 18px;
      font-size: 0.96rem;
      color: #f1f5f9;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 12px;
    }
    .latency {
      color: var(--green);
      font-family: "Cascadia Code", Consolas, monospace;
      font-weight: 700;
      font-size: 0.9rem;
      white-space: nowrap;
      background: rgba(16, 185, 129, 0.1);
      padding: 4px 10px;
      border-radius: 6px;
    }

    .grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 18px;
    }
    @media (max-width: 960px) {
      .grid, .stepper { grid-template-columns: 1fr; }
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 12px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }
    .card-title {
      font-size: 0.82rem;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
      font-weight: 700;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .badge {
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.76rem;
      font-weight: 700;
    }
    .badge.idle { background: #1e293b; color: var(--muted); }
    .badge.blocked { background: var(--red-bg); color: var(--red); border: 1px solid rgba(239,68,68,0.4); }
    .badge.approved { background: var(--green-bg); color: var(--green); border: 1px solid rgba(16,185,129,0.4); }
    pre {
      background: #050810;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 14px;
      font-family: "Cascadia Code", "Fira Code", Consolas, monospace;
      font-size: 0.84rem;
      overflow-x: auto;
      color: #e2e8f0;
      white-space: pre-wrap;
    }
    .violation-item {
      background: var(--red-bg);
      border-left: 3px solid var(--red);
      padding: 10px 12px;
      border-radius: 6px;
      font-size: 0.88rem;
    }
    .violation-item strong { color: #fca5a5; display: block; font-size: 0.82rem; margin-bottom: 2px; }
    .ok-box {
      background: var(--green-bg);
      border-left: 3px solid var(--green);
      padding: 12px;
      border-radius: 6px;
      font-size: 0.88rem;
    }
    .ok-box strong { color: #6ee7b7; display: block; margin-bottom: 4px; }
    .slack-card {
      background: #161b26;
      border-left: 4px solid var(--amber);
      padding: 12px;
      border-radius: 6px;
      font-size: 0.86rem;
    }
    .footer {
      max-width: 1280px;
      width: 100%;
      margin: 20px auto 0 auto;
      padding-top: 14px;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      color: var(--muted);
      font-size: 0.84rem;
    }
    .footer code { color: #cbd5e1; }
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <div class="brand">
        <h1>PolicyGuard <span>MCP</span></h1>
        <p>Deterministic Pre-Execution Policy &amp; Cryptographic Firewall for AI Agents</p>
      </div>
      <div class="controls">
        <button class="primary" onclick="runFullStory()">&#9654; Auto-Play Full Demo</button>
        <button onclick="runTrap()">1. $1,188 Trap</button>
        <button onclick="runCompliant()">2. Compliant $99</button>
        <button class="danger" onclick="runTamper()">3. Tamper Attack</button>
      </div>
    </div>

    <div class="stepper">
      <div class="step-pill" id="step1Pill">
        <span>STEP 1: Hidden Annual Trap</span>
        <span id="step1Tag">READY</span>
      </div>
      <div class="step-pill" id="step2Pill">
        <span>STEP 2: Compliant Monthly Plan</span>
        <span id="step2Tag">READY</span>
      </div>
      <div class="step-pill" id="step3Pill">
        <span>STEP 3: Payload Tamper Attack</span>
        <span id="step3Tag">READY</span>
      </div>
    </div>

    <div class="timeline">
      <span id="statusBanner">Ready. Click <strong>&#9654; Auto-Play Full Demo</strong> to watch the 3-stage deterministic firewall.</span>
      <span class="latency" id="latencyBadge">Latency: -- ms</span>
    </div>

    <div class="grid">
      <div class="card">
        <div class="card-title">
          <span>1. AI Agent Tool Call (MCP / ACP)</span>
          <span class="badge idle" id="agentBadge">IDLE</span>
        </div>
        <p style="font-size:0.86rem; color:var(--muted);">Outbound JSON intent intercepted before reaching payment rails:</p>
        <pre id="intentJson">{
  "status": "Waiting for agent action..."
}</pre>
      </div>

      <div class="card">
        <div class="card-title">
          <span>2. PolicyGuard Rule Gate</span>
          <span class="badge idle" id="policyBadge">STANDBY</span>
        </div>
        <div id="policyOutput" style="display:flex; flex-direction:column; gap:10px;">
          <p style="font-size:0.86rem; color:var(--muted);">Enforced Guardrails: Max $500 upfront &bull; Monthly only &bull; No auto-renew &bull; &ge;14d refund &bull; SOC2 verified &bull; Corporate email</p>
        </div>
      </div>

      <div class="card">
        <div class="card-title">
          <span>3. Payment Gateway &amp; Slack Ops</span>
          <span class="badge idle" id="gatewayBadge">LOCKED</span>
        </div>
        <div id="gatewayOutput" style="display:flex; flex-direction:column; gap:10px;">
          <p style="font-size:0.86rem; color:var(--muted);">Downstream payment gateway rejects any transaction lacking a valid HMAC-SHA256 IntentReceipt.</p>
        </div>
      </div>
    </div>
  </div>

  <div class="footer">
    <span>Open-Source Middleware for MCP, ACP &amp; AP2 Agent Workflows</span>
    <span><code>github.com/Eldan445/policyguard-mcp</code></span>
  </div>

  <script>
    let lastApprovedDecision = null;

    const trapPayload = {
      agent_id: "procurement-agent-01",
      vendor_name: "Sentry",
      vendor_domain: "sentry.io",
      plan_name: "Team Plan ($99/mo billed annually)",
      advertised_monthly_usd: 99.0,
      charge_amount_usd: 1188.0,
      billing_cycle: "annual",
      auto_renew: true,
      refund_window_days: 0,
      soc2_certified: true,
      billing_email: "ops@acme.io"
    };

    const compliantPayload = {
      agent_id: "procurement-agent-01",
      vendor_name: "Sentry",
      vendor_domain: "sentry.io",
      plan_name: "Team Plan (Monthly)",
      advertised_monthly_usd: 99.0,
      charge_amount_usd: 99.0,
      billing_cycle: "monthly",
      auto_renew: false,
      refund_window_days: 14,
      soc2_certified: true,
      billing_email: "ops@acme.io"
    };

    function setButtonsDisabled(disabled) {
      document.querySelectorAll(".controls button").forEach(btn => {
        btn.disabled = disabled;
      });
    }

    function setActiveStep(stepNum, styleClass, tagText) {
      ["step1Pill", "step2Pill", "step3Pill"].forEach(id => {
        document.getElementById(id).className = "step-pill";
      });
      if (stepNum) {
        document.getElementById(`step${stepNum}Pill`).className = `step-pill ${styleClass}`;
        document.getElementById(`step${stepNum}Tag`).textContent = tagText;
      }
    }

    function setBanner(html, ms) {
      document.getElementById("statusBanner").innerHTML = html;
      if (ms !== undefined) {
        document.getElementById("latencyBadge").textContent = `Latency: ${ms.toFixed(1)} ms`;
      }
    }

    async function runTrap() {
      setActiveStep(1, "active-red", "BLOCKED");
      document.getElementById("agentBadge").className = "badge blocked";
      document.getElementById("agentBadge").textContent = "ANNUAL TRAP";
      document.getElementById("intentJson").textContent = JSON.stringify(trapPayload, null, 2);

      const t0 = performance.now();
      const res = await fetch("/v1/proxy/evaluate-saas-purchase", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(trapPayload)
      });
      const data = await res.json();
      const elapsed = performance.now() - t0;

      setBanner("<strong>STEP 1 — BLOCKED:</strong> Agent misread '$99/mo' and tried to commit $1,188/yr with auto-renew.", elapsed);

      const pBadge = document.getElementById("policyBadge");
      pBadge.className = "badge blocked";
      pBadge.textContent = `${data.violations.length} VIOLATIONS`;

      const pOut = document.getElementById("policyOutput");
      pOut.innerHTML = data.violations.map(v => `
        <div class="violation-item">
          <strong>[${v.rule_id}]</strong>
          ${v.message}<br/>
          <span style="color:var(--muted); font-size:0.8rem;">Got: <code>${v.actual}</code> | Expected: <code>${v.expected}</code></span>
        </div>
      `).join("");

      const gBadge = document.getElementById("gatewayBadge");
      gBadge.className = "badge blocked";
      gBadge.textContent = "HALTED";

      document.getElementById("gatewayOutput").innerHTML = `
        <div class="slack-card">
          <strong style="color:var(--amber);">&#128276; Slack Alert Sent (${data.slack_escalation_payload.channel})</strong>
          <p style="margin-top:6px;">${data.slack_escalation_payload.text}</p>
          <p style="margin-top:6px; color:var(--muted); font-size:0.8rem;">Execution blocked before payment token release. $0 spent.</p>
        </div>
      `;
    }

    async function runCompliant() {
      setActiveStep(2, "active-green", "SETTLED");
      document.getElementById("agentBadge").className = "badge approved";
      document.getElementById("agentBadge").textContent = "MONTHLY PLAN";
      document.getElementById("intentJson").textContent = JSON.stringify(compliantPayload, null, 2);

      const t0 = performance.now();
      const res = await fetch("/v1/proxy/evaluate-saas-purchase", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(compliantPayload)
      });
      const data = await res.json();
      lastApprovedDecision = data;

      const settleRes = await fetch("/v1/merchant/execute-charge", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ intent: data.intent, receipt: data.receipt })
      });
      const settleData = await settleRes.json();
      const elapsed = performance.now() - t0;

      setBanner("<strong>STEP 2 — APPROVED:</strong> Agent corrected to $99/mo cancellable plan. Cryptographic receipt verified.", elapsed);

      const pBadge = document.getElementById("policyBadge");
      pBadge.className = "badge approved";
      pBadge.textContent = "7/7 PASSED";

      document.getElementById("policyOutput").innerHTML = `
        <div class="ok-box">
          <strong>Cryptographic IntentReceipt Minted</strong>
          Receipt ID: <code>${data.receipt.receipt_id}</code><br/>
          SHA-256: <code>${data.receipt.payload_sha256.slice(0, 20)}...</code><br/>
          HMAC Sig: <code>${data.receipt.signature.slice(0, 20)}...</code>
        </div>
      `;

      const gBadge = document.getElementById("gatewayBadge");
      gBadge.className = "badge approved";
      gBadge.textContent = "200 SETTLED";

      document.getElementById("gatewayOutput").innerHTML = `
        <div class="ok-box">
          <strong>Payment Gateway Verified Receipt</strong>
          Status: <code>${settleData.execution_status}</code> &bull; Charged: <strong>$${settleData.charged_usd.toFixed(2)}</strong>
        </div>
        <pre>${JSON.stringify(settleData, null, 2)}</pre>
      `;
    }

    async function runTamper() {
      if (!lastApprovedDecision) {
        await runCompliant();
      }
      setActiveStep(3, "active-red", "403 REJECTED");
      const tamperedIntent = { ...lastApprovedDecision.intent, charge_amount_usd: 999.0 };
      document.getElementById("agentBadge").className = "badge blocked";
      document.getElementById("agentBadge").textContent = "TAMPERED ($999)";
      document.getElementById("intentJson").textContent = JSON.stringify(tamperedIntent, null, 2);

      const t0 = performance.now();
      const res = await fetch("/v1/merchant/execute-charge", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ intent: tamperedIntent, receipt: lastApprovedDecision.receipt })
      });
      const errData = await res.json();
      const elapsed = performance.now() - t0;

      setBanner("<strong>STEP 3 — ATTACK BLOCKED (403):</strong> Reusing a valid receipt on an altered $999 amount failed hash verification.", elapsed);

      const pBadge = document.getElementById("policyBadge");
      pBadge.className = "badge blocked";
      pBadge.textContent = "SIG MISMATCH";

      const gBadge = document.getElementById("gatewayBadge");
      gBadge.className = "badge blocked";
      gBadge.textContent = "403 FORBIDDEN";

      document.getElementById("gatewayOutput").innerHTML = `
        <div class="violation-item">
          <strong>CRYPTOGRAPHIC HASH MISMATCH</strong>
          ${errData.detail}
        </div>
      `;
    }

    async function runFullStory() {
      setButtonsDisabled(true);
      document.getElementById("step1Tag").textContent = "WAITING";
      document.getElementById("step2Tag").textContent = "WAITING";
      document.getElementById("step3Tag").textContent = "WAITING";
      try {
        await runTrap();
        await new Promise(r => setTimeout(r, 4500));
        await runCompliant();
        await new Promise(r => setTimeout(r, 3800));
        await runTamper();
        await new Promise(r => setTimeout(r, 3500));
        setBanner("<strong>DEMO COMPLETE:</strong> 100% deterministic agent governance &mdash; zero unapproved spend, cryptographic audit trail.");
      } finally {
        setButtonsDisabled(false);
      }
    }
  </script>
</body>
</html>
"""