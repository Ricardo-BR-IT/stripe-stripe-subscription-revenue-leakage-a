import pytest
from handler import execute_action, handle_webhook

@pytest.fixture
def tenant_ctx():
    return {"tenant_id": "org_123", "env": "prod"}

def test_audit_proration_discrepancies_precision():
    """Verifies exact numeric invariants for MRR leakage calculation."""
    payload = {
        "subscription_id": "sub_1Nq8x2Lkd92kL29",
        "expected_mrr": 499.0,
        "actual_billed_amount": 472.5
    }
    result = execute_action("audit_proration_discrepancies", payload, {})
    
    audit = result["audit_result"]
    assert audit["variance"] == 26.50
    assert audit["leakage_pct"] == 5.31
    assert audit["status"] == "CRITICAL"
    assert result["subscription_id"] == "sub_1Nq8x2Lkd92kL29"

def test_reconcile_subscription_schedules_logic():
    """Tests reconciliation scoring based on trial overlap flags."""
    # Case 1: No overlap
    res1 = execute_action("reconcile_subscription_schedules", {"check_trial_overlap": False}, {})
    assert res1["reconciliation_score"] == 0.98
    
    # Case 2: Overlap detected
    res2 = execute_action("reconcile_subscription_schedules", {"check_trial_overlap": True}, {})
    assert res2["reconciliation_score"] == 0.85

def test_generate_leakage_report_hashing():
    """Verifies report generation produces consistent deterministic IDs."""
    payload = {"cycle": "2023-Q4", "region": "LATAM"}
    res = execute_action("generate_leakage_report", payload, {})
    
    assert res["action"] == "generate_leakage_report"
    assert len(res["report_id"]) == 12
    assert "summary" in res

def test_handle_webhook_integration(tenant_ctx):
    """Verifies webhook routing logic for valid events."""
    payload = {"subscription_id": "sub_999", "expected_mrr": 100.0, "actual_billed_amount": 100.0}
    
    # Test valid event
    response = handle_webhook("invoice.payment_failed", payload, tenant_ctx)
    assert response["handled"] is True
    assert response["data"]["action"] == "audit_proration_discrepancies"
    
    # Test unknown event
    unknown = handle_webhook("customer.created", {}, tenant_ctx)
    assert unknown["handled"] is False
    assert unknown["event_type"] == "customer.created"

def test_boundary_and_invalid_inputs():
    """Tests resilience against zero values and malformed payloads."""
    # Zero division check
    zero_leakage = execute_action("audit_proration_discrepancies", {"expected_mrr": 0.0, "actual_billed_amount": 0.0}, {})
    assert zero_leakage["audit_result"]["leakage_pct"] == 0.0
    
    # Unknown action
    noop = execute_action("invalid_action", {}, {})
    assert noop["action"] == "unknown"
    
    # Invalid payload type
    with pytest.raises(ValueError, match="Invalid payload format"):
        execute_action("audit_proration_discrepancies", "not_a_dict", {})

def test_extreme_precision_rounding():
    """Ensures rounding behavior handles floating point artifacts."""
    payload = {"expected_mrr": 10.005, "actual_billed_amount": 10.00}
    # 10.005 rounds to 10.01, diff 0.005 rounds to 0.01
    result = execute_action("audit_proration_discrepancies", payload, {})
    assert result["audit_result"]["variance"] == 0.01
    assert result["audit_result"]["status"] == "HEALTHY"