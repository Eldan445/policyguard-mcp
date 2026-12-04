from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from mcp.server.mcpserver import MCPServer
from pydantic import BaseModel

from demo_ui import DEMO_HTML
from policy_engine import (
    CompanyPolicy,
    IntentReceipt,
    PolicyDecision,
    SaaSPurchaseIntent,
    evaluate_purchase_policy,
    verify_receipt,
)

app = FastAPI(title="PolicyGuard Deterministic AI Proxy", version="0.1.0")
mcp = MCPServer("PolicyGuard-MCP")
ACTIVE_POLICY = CompanyPolicy()


class PaymentExecutionRequest(BaseModel):
    intent: SaaSPurchaseIntent
    receipt: IntentReceipt


@app.get("/")
def root() -> dict:
    return {
        "service": "PolicyGuard Deterministic AI Proxy",
        "status": "online",
        "demo_url": "/demo",
        "docs_url": "/docs",
        "evaluate_endpoint": "/v1/proxy/evaluate-saas-purchase",
    }


@app.get("/demo", response_class=HTMLResponse)
def visual_demo() -> str:
    """Interactive dark-mode dashboard for live walkthroughs and screen recordings."""
    return DEMO_HTML


@app.post("/v1/proxy/evaluate-saas-purchase", response_model=PolicyDecision)
def http_evaluate_purchase(intent: SaaSPurchaseIntent) -> PolicyDecision:
    """
    Pre-execution firewall endpoint.
    Agents or ACP/AP2 middleware call this before releasing a payment token.
    """
    decision = evaluate_purchase_policy(intent, ACTIVE_POLICY)
    return decision


@app.post("/v1/merchant/execute-charge")
def downstream_payment_gateway(payload: PaymentExecutionRequest) -> dict:
    """
    Simulated downstream payment/ACP execution endpoint that refuses any
    charge lacking a valid cryptographic IntentReceipt from PolicyGuard.
    """
    if not verify_receipt(payload.intent, payload.receipt):
        raise HTTPException(
            status_code=403,
            detail="Invalid, expired, or tampered PolicyGuard IntentReceipt. Execution rejected.",
        )
    return {
        "execution_status": "SETTLED",
        "vendor": payload.intent.vendor_name,
        "charged_usd": payload.intent.charge_amount_usd,
        "receipt_id": payload.receipt.receipt_id,
    }


@mcp.tool()
def approve_saas_purchase(
    agent_id: str,
    vendor_name: str,
    vendor_domain: str,
    plan_name: str,
    advertised_monthly_usd: float,
    charge_amount_usd: float,
    billing_cycle: str,
    auto_renew: bool,
    refund_window_days: int,
    soc2_certified: bool,
    billing_email: str,
) -> dict:
    """
    Deterministic pre-execution policy gate for B2B SaaS purchases.
    Validates contract terms, spend limits, and vendor compliance before issuing
    a cryptographic payment authorization receipt.
    """
    intent = SaaSPurchaseIntent(
        agent_id=agent_id,
        vendor_name=vendor_name,
        vendor_domain=vendor_domain,
        plan_name=plan_name,
        advertised_monthly_usd=advertised_monthly_usd,
        charge_amount_usd=charge_amount_usd,
        billing_cycle=billing_cycle,  # type: ignore[arg-type]
        auto_renew=auto_renew,
        refund_window_days=refund_window_days,
        soc2_certified=soc2_certified,
        billing_email=billing_email,
    )
    decision = evaluate_purchase_policy(intent, ACTIVE_POLICY)
    return decision.model_dump()


if __name__ == "__main__":
    # Run as an MCP stdio server when invoked directly: `python proxy_server.py`
    mcp.run()