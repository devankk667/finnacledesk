# Module 4: Requirements verification questions

## 1. What happens when multiple rules fail?
The tests show that FIN-008 (duplicate) wins over FIN-003 (deadline) when both fail. Should FIN-003 also win over FIN-001 (meal limit), or does the order only matter for refusals versus manager review?

**Options:**
- A. Refusals always win: check duplicates first, then deadline, and if either fails the claim is refused with that rule_id. Meal limit only affects claims that pass both.
- B. All three checks always run, but only the first failure determines decision and decided_by.
- C. Stop at the first failure and don't check the remaining rules.
- D. Other (please describe)

**Recommended:** A — the tests show duplicates and late claims are refused, while meal limit problems go to manager review. This means refusals take priority, which is what option A describes.

[Answer]: A

## 2. What counts as "extra spaces" when comparing vendors?
The test uses "Cafe  Aroma " (two spaces between words, trailing space) matching "CAFE AROMA". Should I normalize to single spaces between words and strip leading/trailing, or something else?

**Options:**
- A. Split on whitespace and rejoin with single spaces, also strip leading/trailing: "Cafe  Aroma " becomes "cafe aroma".
- B. Replace all whitespace runs with a single space: "Cafe  Aroma " becomes "cafe aroma".
- C. Only strip leading/trailing, leaving internal spacing alone.
- D. Other (please describe)

**Recommended:** A — this handles all the test cases and is a standard normalization approach.

[Answer]: A

## 3. How should I format the "checked" field for each rule?
The test verifies that each check has a non-empty "checked" field, but doesn't specify the format. Should I show both sides of the comparison?

**Options:**
- A. Show both values: "₹2,600 against limit ₹2,500 for grade 3"
- B. Show what was compared with the result: "amount ₹2,600, limit ₹2,500"
- C. Brief statement: "meal limit for grade 3"
- D. Other (please describe)

**Recommended:** A — following the pattern in `claim_decision.py` which shows comparisons like "₹2,600 against the limit of ₹2,500".

[Answer]: A

## 4. What should the "name" field contain for each rule?
The structure has rule_id, name, checked, and passed. Should the name be a short description of what the rule does?

**Options:**
- A. Copy from the rule card or handbook: "Meal limit by grade", "Claim age deadline", "Duplicate detection"
- B. Brief active description: "Within meal limit", "Within deadline", "Not a duplicate"
- C. Rule ID with description: "FIN-001: Meal limit"
- D. Other (please describe)

**Recommended:** A — descriptive names that explain what the rule checks, independent of whether it passed.

[Answer]: A

## 5. When a grade has no known limit, should the check still record what it looked for?
If the grade is "" or "4" (not in the rules), should the FIN-001 check show what was attempted?

**Options:**
- A. Show the grade and state no limit was found: "grade 4: no meal limit defined"
- B. Show the grade and the amount: "₹1,200 for grade 4 (no limit defined)"
- C. Generic message: "no meal limit for this grade"
- D. Other (please describe)

**Recommended:** B — shows all the facts, making it easier to understand why it went to manager review.

[Answer]: B

## 6. For the duplicate check, should the "checked" field explain the normalization?
Should I show that "Cafe  Aroma " matched "CAFE AROMA" in earlier claims, or just state whether a duplicate was found?

**Options:**
- A. Show vendor and date: "Cafe Aroma on 2026-12-07: found in earlier claims"
- B. Show normalized form: "cafe aroma on 2026-12-07 (normalized)"
- C. Simple statement: "vendor Cafe Aroma, date 2026-12-07"
- D. Other (please describe)

**Recommended:** C — the normalization is an implementation detail; the check should show what the employee entered.

[Answer]: C

---

## Assumptions

1. **Date parsing:** The `expense_date` arrives as a string "YYYY-MM-DD" and I'll convert it to `datetime.date` for comparison with `today`.

2. **Amount precision:** The amount is already a number (the tests pass integers and the claim dict shows `float(claim["amount"])`), so I don't need to parse it.

3. **Empty earlier_claims:** An empty list means no duplicates are possible, so FIN-008 always passes.

4. **Vendor normalization is case-insensitive:** "CAFE" matches "Cafe" matches "cafe".

5. **Decision priority:** If nothing fails, return "approved" with "AUTO-001". If FIN-008 or FIN-003 fails, return "refused" with that rule_id. If only FIN-001 fails (or the grade has no limit), return "manager_review" with decided_by "".

Please fill in your answers above, and let me know if any assumption needs to change.
