"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def _parse_date(date_text: str) -> date:
    """Parse a "YYYY-MM-DD" string into a datetime.date (dates, never text, are compared)."""
    y, m, d = date_text.strip().split("-")
    return date(int(y), int(m), int(d))


def _norm_vendor(vendor: str) -> str:
    """One spelling per vendor: lowercase, single spaces ("Cafe  Aroma " is "cafe aroma")."""
    return " ".join(vendor.split()).lower()


def _rupees(amount: float) -> str:
    return f"₹{amount:,.0f}" if float(amount).is_integer() else f"₹{amount:,.2f}"


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with four rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The four rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.
    - FIN-009 same vendor within 7 days: flags suspicious if another claim from the same vendor
      is within 7 days (1-7 days, not 8+) of this claim's expense_date, in either direction.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all four rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, same vendor
      within 7 days, or no limit known for the grade): anything not clearly fine goes to a person,
      never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    expense = _parse_date(claim["expense_date"])
    amount = float(claim["amount"])
    grade = (claim.get("grade") or "").strip()

    # FIN-008's lookup set, built once: (normalized vendor, date) for every earlier claim.
    seen = {(_norm_vendor(c["vendor"]), _parse_date(c["expense_date"])) for c in earlier_claims}

    # FIN-001: the meal limit for this grade, from the rule card.
    limit = rules["meal_limit"].get(grade)
    if limit is None:
        check1 = {"rule_id": "FIN-001", "name": "Meal limit by grade",
                   "checked": f"{_rupees(amount)} for grade {grade or 'unknown'}: no meal limit defined",
                   "passed": False}
    else:
        check1 = {"rule_id": "FIN-001", "name": "Meal limit by grade",
                   "checked": f"{_rupees(amount)} against the limit of {_rupees(limit)} for grade {grade}",
                   "passed": amount <= limit}

    # FIN-003: the deadline, in days between the expense and today.
    age = (today - expense).days
    check2 = {"rule_id": "FIN-003", "name": "Claim age deadline",
              "checked": f"{age} days old against the deadline of {rules['max_age_days']} days",
              "passed": age <= rules["max_age_days"]}

    # FIN-008: one set lookup for (vendor, date).
    duplicate = (_norm_vendor(claim["vendor"]), expense) in seen
    check3 = {"rule_id": "FIN-008", "name": "Duplicate detection",
              "checked": (f"vendor {claim['vendor'].strip()}, date {expense.isoformat()}: "
                          f"{'found in earlier claims' if duplicate else 'not in earlier claims'}"),
              "passed": not duplicate}

    # FIN-009: same vendor within 7 days (1-7 days apart, not 8+), checking both directions.
    this_vendor = _norm_vendor(claim["vendor"])
    anomaly_found = False
    for earlier in earlier_claims:
        earlier_vendor = _norm_vendor(earlier["vendor"])
        earlier_date = _parse_date(earlier["expense_date"])
        gap = abs((expense - earlier_date).days)
        if this_vendor == earlier_vendor and 1 <= gap <= 7:
            anomaly_found = True
            break
    check4 = {"rule_id": "FIN-009", "name": "Same vendor within 7 days",
              "checked": f"Same vendor within 7 days: {'found' if anomaly_found else 'not found'}",
              "passed": not anomaly_found}

    checks = [check1, check2, check3, check4]

    # The decision ladder: refusals first, then anything unclear to a person,
    # and only a pass on all four rules reaches approval.
    if not check3["passed"]:
        decision, decided_by = "refused", "FIN-008"
    elif not check2["passed"]:
        decision, decided_by = "refused", "FIN-003"
    elif not check4["passed"]:
        decision, decided_by = "manager_review", ""
    elif not check1["passed"]:
        decision, decided_by = "manager_review", ""
    else:
        decision, decided_by = "approved", "AUTO-001"

    return {"decision": decision, "decided_by": decided_by, "checks": checks}
