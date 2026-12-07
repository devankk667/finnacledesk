from datetime import datetime, timedelta, timezone

import pytest

import approvals
import claims_store


def test_default_expiry_is_48_hours(monkeypatch):
    monkeypatch.delenv("APPROVAL_LINK_HOURS", raising=False)
    assert approvals.link_hours() == 48


@pytest.mark.parametrize("value", ["24", "72"])
def test_expiry_duration_is_configurable(monkeypatch, value):
    monkeypatch.setenv("APPROVAL_LINK_HOURS", value)
    assert approvals.link_hours() == int(value)


@pytest.mark.parametrize("value", ["0", "-1", "abc", "8761"])
def test_invalid_expiry_duration_is_rejected(monkeypatch, value):
    monkeypatch.setenv("APPROVAL_LINK_HOURS", value)
    with pytest.raises(ValueError, match="APPROVAL_LINK_HOURS"):
        approvals.link_hours()


def test_new_request_uses_configured_duration(monkeypatch, tmp_path):
    monkeypatch.setenv("FINNACLE_DB_PATH", str(tmp_path / "claims.db"))
    monkeypatch.setenv("APPROVAL_LINK_HOURS", "72")
    monkeypatch.setattr(approvals, "KEY_PATH", tmp_path / "approval.key")
    claims_store.ensure_db()
    claims_store.save_decided_claim(
        {"employee_id": "E013", "vendor": "TEST CAFE", "expense_date": "2026-12-06", "amount": 1800, "category": "meal"},
        {"decision": "manager_review", "decided_by": "", "flagged": True, "flag_reason": "test", "checks": []},
    )
    claim = claims_store.get_claims_for("E013")[0]
    before = datetime.now(timezone.utc).replace(microsecond=0)
    result = approvals.request_approval(claim)
    expected = int((before + timedelta(hours=72)).timestamp())
    assert abs(result["expires_at"] - expected) <= 1
