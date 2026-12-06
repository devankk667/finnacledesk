"""Module 4 Extension: anomaly check (FIN-009). Tests for same vendor within 7 days."""

from datetime import date

from claim_rules import decide_claim

RULES = {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
TODAY = date(2026, 12, 9)


def claim(amount=1200, expense_date="2026-12-07", vendor="Cafe Aroma", grade="3"):
    return {"employee_id": "E012", "grade": grade, "vendor": vendor, "expense_date": expense_date, "amount": amount}


def decide(c, earlier=()):
    return decide_claim(c, RULES, list(earlier), TODAY)


def test_same_vendor_within_7_days_goes_to_manager_review():
    """Claim from same vendor 5 days after an earlier claim goes to manager_review."""
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-12-02"}]
    result = decide(claim(expense_date="2026-12-07"), earlier)
    assert (result["decision"], result["decided_by"]) == ("manager_review", "")
    assert result["checks"][3]["rule_id"] == "FIN-009"
    assert not result["checks"][3]["passed"]


def test_same_vendor_8_days_apart_passes_anomaly_check():
    """Claim from same vendor 8 days after an earlier claim passes FIN-009 and is approved."""
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-29"}]
    result = decide(claim(expense_date="2026-12-07"), earlier)
    assert result["checks"][3]["rule_id"] == "FIN-009"
    assert result["checks"][3]["passed"]
    assert result["decision"] == "approved"


def test_duplicate_wins_over_anomaly():
    """A duplicate (FIN-008) is refused, even if anomaly (FIN-009) also fails."""
    earlier = [
        {"vendor": "Cafe Aroma", "expense_date": "2026-12-07"},  # duplicate
        {"vendor": "Cafe Aroma", "expense_date": "2026-12-02"}   # within 7 days
    ]
    result = decide(claim(expense_date="2026-12-07"), earlier)
    assert (result["decision"], result["decided_by"]) == ("refused", "FIN-008")
    assert not result["checks"][2]["passed"]  # FIN-008 duplicate
    assert not result["checks"][3]["passed"]  # FIN-009 anomaly (also recorded)


def test_deadline_wins_over_anomaly():
    """A late claim (FIN-003) is refused, even if anomaly (FIN-009) also fails."""
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-03"}]  # within 7 days of 2026-11-01
    result = decide(claim(expense_date="2026-11-01"), earlier)  # 38 days old
    assert (result["decision"], result["decided_by"]) == ("refused", "FIN-003")
    assert not result["checks"][1]["passed"]  # FIN-003 deadline
    assert not result["checks"][3]["passed"]  # FIN-009 anomaly (also recorded)


def test_anomaly_check_in_checks_list():
    """Every claim's result includes four checks: FIN-001, FIN-003, FIN-008, FIN-009."""
    result = decide(claim())
    assert len(result["checks"]) == 4
    assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008", "FIN-009"]
    for check in result["checks"]:
        assert "rule_id" in check and "name" in check and "checked" in check and "passed" in check


def test_vendor_normalization_in_anomaly():
    """Vendor comparison ignores capitals and extra spaces, same as FIN-008."""
    earlier = [{"vendor": "CAFE  AROMA", "expense_date": "2026-12-02"}]
    result = decide(claim(vendor="Cafe Aroma", expense_date="2026-12-07"), earlier)
    assert result["checks"][3]["rule_id"] == "FIN-009"
    assert not result["checks"][3]["passed"]  # vendors match after normalization


def test_exactly_7_days_triggers_anomaly():
    """A gap of exactly 7 days counts as within 7 days."""
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-30"}]
    result = decide(claim(expense_date="2026-12-07"), earlier)  # exactly 7 days
    assert result["checks"][3]["rule_id"] == "FIN-009"
    assert not result["checks"][3]["passed"]


def test_anomaly_checks_both_directions():
    """The 7-day window is symmetric: earlier claim can be before or after this claim."""
    earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-12-10"}]  # 5 days in the future
    result = decide(claim(expense_date="2026-12-05"), earlier)
    assert result["checks"][3]["rule_id"] == "FIN-009"
    assert not result["checks"][3]["passed"]
