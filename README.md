# PolicyGuard MCP

**Deterministic Pre-Execution Policy & Cryptographic Verification Proxy for AI Agents.**

LLMs are probabilistic; financial commitments, cloud mutations, and SaaS contracts cannot be. PolicyGuard sits between any AI agent (MCP, ACP, or AP2) and external execution tools to enforce hard deterministic rules and mint tamper-evident HMAC-SHA256 `IntentReceipts` before funds or irreversible API calls execute.

## Quickstart

```bash
git clone [https://github.com/Eldan445/policyguard-mcp.git](https://github.com/Eldan445/policyguard-mcp.git)
cd policyguard-mcp
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt