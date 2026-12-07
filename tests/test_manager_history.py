from contextlib import closing

import approvals
import claims_store
import links


def test_winning_decision_is_logged_once(monkeypatch, tmp_path):
    monkeypatch.setenv("FINNACLE_DB_PATH", str(tmp_path / "claims.db"))
    monkeypatch.setattr(approvals, "KEY_PATH", tmp_path / "approval.key")
    claims_store.ensure_db()
    claims_store.save_decided_claim(
        {"employee_id": "E013", "vendor": "TEST CAFE", "expense_date": "2026-12-06",
         "amount": 1800, "category": "meal"},
        {"decision": "manager_review", "decided_by": "", "flagged": True, "flag_reason": "test", "checks": []},
    )
    claim = claims_store.get_claims_for("E013")[0]
    request = approvals.request_approval(claim)
    token = links.make_token(claim["claim_id"], "approve", request["expires_at"], approvals._load_key())

    first = approvals.decide(token)
    second = approvals.decide(token)

    assert first["outcome"] == "recorded"
    assert second["outcome"] == "already"
    history = approvals.decision_history()
    assert len(history) == 1
    assert (history[0]["claim_id"], history[0]["decision"], history[0]["decided_by"]) == (claim["claim_id"], "approve", "manager")
    assert history[0]["decided_at"]


def test_history_page_shows_recorded_decisions(monkeypatch, tmp_path):
    from fastapi.testclient import TestClient
    import main

    monkeypatch.setenv("FINNACLE_DB_PATH", str(tmp_path / "claims.db"))
    claims_store.ensure_db()
    page = TestClient(main.app).get("/manager/history")
    assert page.status_code == 200
    assert "Manager decision history" in page.text
    assert "No manager decisions" in page.text
