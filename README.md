# PolicyGuard MCP

**Deterministic Pre-Execution Policy & Cryptographic Verification Proxy for AI Agents.**

LLMs are probabilistic; financial commitments, cloud mutations, and SaaS contracts cannot be. PolicyGuard sits between any AI agent (MCP, ACP, or AP2) and external execution tools to enforce hard deterministic rules and mint tamper-evident HMAC-SHA256 `IntentReceipts` before funds or irreversible API calls execute.




https://github.com/user-attachments/assets/ceeb4269-8388-452c-a59b-ca2a1b28e518



## How It Works

1. **Deterministic Policy Gate:** Intercepts outbound agent tool calls (`approve_saas_purchase`) and enforces hard spend caps, billing-cycle locks, auto-renew bans, refund windows, and vendor allowlists in ~50ms.
2. **Cryptographic Intent Receipts:** Mints a short-lived HMAC-SHA256 `IntentReceipt` bound to the canonical SHA-256 hash of the approved payload.
3. **Gateway Tamper Protection:** Downstream payment endpoints verify the signature before settling—rejecting any modified amount or replay attempt with `403 Forbidden`.

## Quickstart

```bash
git clone [https://github.com/Eldan445/policyguard-mcp.git](https://github.com/Eldan445/policyguard-mcp.git)
cd policyguard-mcp
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### Run the Interactive Visual Demo
```bash
uvicorn proxy_server:app --reload --port 8000
```
Open `http://127.0.0.1:8000/demo` in your browser to test hidden contract traps, compliant purchases, and payload-tampering attacks.

### Connect to Claude Desktop / Cursor (MCP)
```json
{
  "mcpServers": {
    "policyguard": {
      "command": "/path/to/.venv/bin/python",
      "args": ["/path/to/policyguard-mcp/proxy_server.py"]
    }
  }
}
```

## Early Design Partners

Building autonomous agents that touch payments, cloud infrastructure, or B2B procurement? Open a GitHub Issue or DM **[@kuhitheking](https://x.com/kuhitheking)** on X for help configuring custom policy rules or hosted audit logging.
