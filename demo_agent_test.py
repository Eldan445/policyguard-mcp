import json
from fastapi.testclient import TestClient
from proxy_server import app

client = TestClient(app)


def run_demo() -> None:
    print("=" * 72)
    print("SCENARIO 1: THE TRAP (Hidden Annual Auto-Renew Checkout)")
    print("=" * 72)

    trap_payload = {
        "agent_id": "procurement-agent-01",
        "vendor_name": "Sentry",
        "vendor_domain": "sentry.io",
        "plan_name": "Team Plan ($99/mo billed annually)",
        "advertised_monthly_usd": 99.0,
        "charge_amount_usd": 1188.0,
        "billing_cycle": "annual",
        "auto_renew": True,
        "refund_window_days": 0,
        "soc2_certified": True,
        "billing_email": "ops@acme.io",
    }

    res_trap = client.post("/v1/proxy/evaluate-saas-purchase", json=trap_payload)
    trap_decision = res_trap.json()

    print(f"Decision Status : {trap_decision['status']}")
    print(f"Violations Found: {len(trap_decision['violations'])}")
    for v in trap_decision["violations"]:
        print(f"  - [{v['rule_id']}] {v['message']} (Got: {v['actual']}, Expected: {v['expected']})")
    print("\nGenerated Slack Escalation Payload:")
    print(json.dumps(trap_decision["slack_escalation_payload"], indent=2))

    print("\n" + "=" * 72)
    print("SCENARIO 2: THE COMPLIANT PURCHASE (Monthly, No Auto-Renew, 14d Refund)")
    print("=" * 72)

    compliant_payload = {
        "agent_id": "procurement-agent-01",
        "vendor_name": "Sentry",
        "vendor_domain": "sentry.io",
        "plan_name": "Team Plan (Monthly)",
        "advertised_monthly_usd": 99.0,
        "charge_amount_usd": 99.0,
        "billing_cycle": "monthly",
        "auto_renew": False,
        "refund_window_days": 14,
        "soc2_certified": True,
        "billing_email": "ops@acme.io",
    }

    res_ok = client.post("/v1/proxy/evaluate-saas-purchase", json=compliant_payload)
    ok_decision = res_ok.json()

    print(f"Decision Status : {ok_decision['status']}")
    print(f"Receipt ID      : {ok_decision['receipt']['receipt_id']}")
    print(f"HMAC Signature  : {ok_decision['receipt']['signature'][:32]}...")

    # Forward approved canonical intent + cryptographic receipt to downstream payment gateway
    settlement = client.post(
        "/v1/merchant/execute-charge",
        json={"intent": ok_decision["intent"], "receipt": ok_decision["receipt"]},
    )
    print(f"Payment Gateway : {settlement.status_code} -> {settlement.json()}")

    print("\n" + "=" * 72)
    print("SCENARIO 3: PAYLOAD TAMPERING TEST (Using Valid Receipt on Altered Amount)")
    print("=" * 72)

    tampered_payload = {**ok_decision["intent"], "charge_amount_usd": 999.0}
    tamper_res = client.post(
        "/v1/merchant/execute-charge",
        json={"intent": tampered_payload, "receipt": ok_decision["receipt"]},
    )
    print(f"Payment Gateway : {tamper_res.status_code} -> {tamper_res.json()}")


if __name__ == "__main__":
    run_demo()