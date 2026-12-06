# Module 4: Requirements

## Goal
Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate expense claims using three finance rules, in plain Python with no AI calls, file access or database queries. This keeps claim decisions based on verifiable facts that cannot be manipulated by prompt injection or adversarial receipt text.

## Functional requirements

### FR1: Check meal limit by grade (FIN-001)
The function checks the claim amount against the meal limit for the employee's grade from the rules dict. If the grade has no limit defined, or if the amount exceeds the limit, the claim goes to manager review (not approval). Exactly at the limit passes.

**Test:** A claim for ₹2,500 with grade "3" (limit ₹2,500) is approved. A claim for ₹2,501 goes to manager review. A claim with grade "" (no limit defined) goes to manager review.

### FR2: Check claim age deadline (FIN-003)
The function compares the expense_date (parsed from string to datetime.date) against today, using the max_age_days from the rules dict. A claim 30 days old passes; 31 days old is refused with decided_by "FIN-003".

**Test:** With today as 2026-12-09, expense_date "2026-11-09" (30 days) is approved. Expense_date "2026-11-08" (31 days) is refused by FIN-003.

### FR3: Detect duplicates (FIN-008)
The function builds a set of (normalized_vendor, date) pairs from earlier_claims, where normalized means lowercase with whitespace split and rejoined as single spaces. If the current claim's vendor and date match any pair in the set, the claim is refused with decided_by "FIN-008".

**Test:** A claim for "Cafe  Aroma " on "2026-12-07" is refused if earlier_claims contains {"vendor": "CAFE AROMA", "expense_date": "2026-12-07"}. Same vendor on a different date is not a duplicate.

### FR4: Decision priority
The function checks all three rules in order (FIN-001, FIN-003, FIN-008) and records each result. The final decision follows this priority:
- If FIN-008 (duplicate) fails: refused, decided_by "FIN-008"
- Else if FIN-003 (deadline) fails: refused, decided_by "FIN-003"
- Else if FIN-001 (meal limit) fails: manager_review, decided_by ""
- Else all three pass: approved, decided_by "AUTO-001"

**Test:** A duplicate claim that is also past the deadline is refused with decided_by "FIN-008" (duplicates win).

### FR5: Check details
Each check in the returned list contains:
- `rule_id`: "FIN-001", "FIN-003" or "FIN-008"
- `name`: descriptive label such as "Meal limit by grade"
- `checked`: what was compared, e.g. "₹2,600 against limit ₹2,500 for grade 3"
- `passed`: True or False

**Test:** `test_each_check_says_what_was_compared` verifies that every check has a non-empty `checked` field and a boolean `passed` field.

## Guardrails

**G1: Pure function with no side effects.** `decide_claim()` receives all data as arguments and returns a dict. It makes no AI calls, reads no files, queries no database, and does not call `datetime.now()`. This design makes it easy to test and impossible to fool with adversarial prompts.

**How enforced:** The function signature requires `today` as an argument, and the tests pass mock data without any setup. The code will use only standard Python operations on the input arguments.

**G2: Conservative escalation.** Anything uncertain goes to manager review, never to automatic approval. Unknown grades, missing limits, or amounts over the limit all trigger manager_review.

**How enforced:** The decision logic explicitly checks for the grade in the rules dict, and defaults to manager_review if not found or if the amount exceeds the limit.

**G3: Refusals have priority.** Duplicate claims and late claims are refused immediately, not escalated. This prevents employees from resubmitting refused claims with small changes.

**How enforced:** The decision logic checks for failed refusal rules (FIN-008, FIN-003) before checking whether to escalate or approve.

## Out of scope
- Validating the receipt category (meal vs other): handled by `claim_decision.py`
- Checking for adversarial text on receipts: handled by `claim_decision.py`
- Applying the automatic approval amount limit (AUTO-001): handled by `claim_decision.py`
- Storing the decision in the database: handled by the calling code
