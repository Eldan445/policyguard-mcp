import hashlib
import hmac
import json
import os
import time
import uuid
from typing import Any, Literal
from pydantic import BaseModel, Field

# In production, load from AWS KMS / HashiCorp Vault / environment secret
SIGNING_SECRET = os.getenv("POLICYGUARD_SIGNING_SECRET", "dev-secret-key-change-in-prod").encode()


class SaaSPurchaseIntent(BaseModel):
    request_id: str = Field(default_factory=lambda: f"req_{uuid.uuid4().hex[:12]}")
    agent_id: str
    vendor_name: str
    vendor_domain: str
    plan_name: str
    advertised_monthly_usd: float
    charge_amount_usd: float
    billing_cycle: Literal["monthly", "annual", "multi_year"]
    auto_renew: bool
    refund_window_days: int
    soc2_certified: bool
    billing_email: str


class CompanyPolicy(BaseModel):
    policy_id: str = "pol_b2b_saas_v1"
    max_upfront_usd: float = 500.0
    allowed_billing_cycles: list[str] = ["monthly"]
    allow_auto_renew: bool = False
    min_refund_window_days: int = 14
    require_soc2: bool = True
    required_billing_domain: str = "acme.io"
    approved_vendor_domains: set[str] = {
        "vercel.com",
        "linear.app",
        "notion.so",
        "openai.com",
        "sentry.io",
    }


class RuleViolation(BaseModel):
    rule_id: str
    severity: Literal["BLOCK", "ESCALATE"]
    field: str
    expected: Any
    actual: Any
    message: str


class IntentReceipt(BaseModel):
    receipt_id: str
    policy_id: str
    request_id: str
    issued_at: int
    expires_at: int
    payload_sha256: str
    signature: str


class PolicyDecision(BaseModel):
    status: Literal["APPROVED", "BLOCKED"]
    request_id: str
    intent: SaaSPurchaseIntent
    violations: list[RuleViolation] = []
    receipt: IntentReceipt | None = None
    slack_escalation_payload: dict[str, Any] | None = None


def _canonical_json(data: dict[str, Any]) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"))


def sign_intent(intent: SaaSPurchaseIntent, policy_id: str) -> IntentReceipt:
    now = int(time.time())
    canonical_payload = _canonical_json(intent.model_dump())
    payload_hash = hashlib.sha256(canonical_payload.encode()).hexdigest()

    receipt_id = f"rcpt_{uuid.uuid4().hex[:16]}"
    expires_at = now + 300  # 5-minute execution window

    signing_input = f"{receipt_id}.{policy_id}.{intent.request_id}.{now}.{expires_at}.{payload_hash}"
    signature = hmac.new(SIGNING_SECRET, signing_input.encode(), hashlib.sha256).hexdigest()

    return IntentReceipt(
        receipt_id=receipt_id,
        policy_id=policy_id,
        request_id=intent.request_id,
        issued_at=now,
        expires_at=expires_at,
        payload_sha256=payload_hash,
        signature=signature,
    )


def verify_receipt(intent: SaaSPurchaseIntent, receipt: IntentReceipt) -> bool:
    if int(time.time()) > receipt.expires_at:
        return False

    canonical_payload = _canonical_json(intent.model_dump())
    expected_hash = hashlib.sha256(canonical_payload.encode()).hexdigest()
    if not hmac.compare_digest(expected_hash, receipt.payload_sha256):
        return False

    signing_input = (
        f"{receipt.receipt_id}.{receipt.policy_id}.{receipt.request_id}."
        f"{receipt.issued_at}.{receipt.expires_at}.{receipt.payload_sha256}"
    )
    expected_sig = hmac.new(SIGNING_SECRET, signing_input.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected_sig, receipt.signature)


def build_slack_escalation(intent: SaaSPurchaseIntent, violations: list[RuleViolation]) -> dict[str, Any]:
    violation_lines = "\n".join(
        f"• *[{v.rule_id}]* {v.message} (Expected: `{v.expected}`, Got: `{v.actual}`)"
        for v in violations
    )
    return {
        "channel": "#finops-agent-approvals",
        "text": f"Blocked AI Agent SaaS Purchase: {intent.vendor_name} (${intent.charge_amount_usd:,.2f})",
        "blocks": [
            {
                "type": "section",
                "text": {
                    "type": "mrkdwn",
                    "text": (
                        f"*PolicyGuard Blocked Execution*\n"
                        f"*Agent:* `{intent.agent_id}` | *Vendor:* `{intent.vendor_name}` (`{intent.vendor_domain}`)\n"
                        f"*Attempted Charge:* `${intent.charge_amount_usd:,.2f}` ({intent.billing_cycle})\n\n"
                        f"*Violations Detected:*\n{violation_lines}"
                    ),
                },
            }
        ],
    }


def evaluate_purchase_policy(
    intent: SaaSPurchaseIntent,
    policy: CompanyPolicy | None = None,
) -> PolicyDecision:
    policy = policy or CompanyPolicy()
    violations: list[RuleViolation] = []

    # 1. Vendor Allowlist Check
    if intent.vendor_domain.lower() not in policy.approved_vendor_domains:
        violations.append(
            RuleViolation(
                rule_id="VENDOR_ALLOWLIST",
                severity="BLOCK",
                field="vendor_domain",
                expected=sorted(policy.approved_vendor_domains),
                actual=intent.vendor_domain,
                message="Vendor domain is not on the approved enterprise allowlist.",
            )
        )

    # 2. Upfront Spend Cap
    if intent.charge_amount_usd > policy.max_upfront_usd:
        violations.append(
            RuleViolation(
                rule_id="MAX_UPFRONT_SPEND",
                severity="ESCALATE",
                field="charge_amount_usd",
                expected=f"<= {policy.max_upfront_usd}",
                actual=intent.charge_amount_usd,
                message=f"Upfront charge exceeds autonomous spend limit of ${policy.max_upfront_usd:.2f}.",
            )
        )

    # 3. Billing Cycle Lock (Prevents hidden annual lock-ins)
    if intent.billing_cycle not in policy.allowed_billing_cycles:
        violations.append(
            RuleViolation(
                rule_id="BILLING_CYCLE_LOCK",
                severity="BLOCK",
                field="billing_cycle",
                expected=policy.allowed_billing_cycles,
                actual=intent.billing_cycle,
                message="Non-monthly billing commitments are prohibited without CFO sign-off.",
            )
        )

    # 4. Auto-Renew Prohibition
    if not policy.allow_auto_renew and intent.auto_renew:
        violations.append(
            RuleViolation(
                rule_id="NO_AUTO_RENEW",
                severity="BLOCK",
                field="auto_renew",
                expected=False,
                actual=True,
                message="Auto-renewing contracts are blocked by company policy.",
            )
        )

    # 5. Refund Window Guarantee
    if intent.refund_window_days < policy.min_refund_window_days:
        violations.append(
            RuleViolation(
                rule_id="MIN_REFUND_WINDOW",
                severity="BLOCK",
                field="refund_window_days",
                expected=f">= {policy.min_refund_window_days} days",
                actual=f"{intent.refund_window_days} days",
                message="Contract does not meet minimum cancellation/refund window.",
            )
        )

    # 6. Security Compliance (SOC2)
    if policy.require_soc2 and not intent.soc2_certified:
        violations.append(
            RuleViolation(
                rule_id="SOC2_REQUIRED",
                severity="BLOCK",
                field="soc2_certified",
                expected=True,
                actual=False,
                message="Vendor lacks active SOC2 certification.",
            )
        )

    # 7. Corporate Billing Identity
    if not intent.billing_email.lower().endswith(f"@{policy.required_billing_domain}"):
        violations.append(
            RuleViolation(
                rule_id="CORPORATE_EMAIL_ONLY",
                severity="BLOCK",
                field="billing_email",
                expected=f"*@{policy.required_billing_domain}",
                actual=intent.billing_email,
                message="Purchase must be registered under an official corporate billing email.",
            )
        )

    if violations:
        return PolicyDecision(
            status="BLOCKED",
            request_id=intent.request_id,
            intent=intent,
            violations=violations,
            slack_escalation_payload=build_slack_escalation(intent, violations),
        )

    receipt = sign_intent(intent, policy.policy_id)
    return PolicyDecision(
        status="APPROVED",
        request_id=intent.request_id,
        intent=intent,
        receipt=receipt,
    )