# Requirements Verification Questions — Module 4 Extension: Anomaly Check

Please answer each question. Mark your choice (A, B, C, D, or Other) and fill in the `[Answer]:` line.

---

## Q1: Where should the anomaly check run in the decision ladder?

The existing ladder is: FIN-008 (duplicate) → FIN-003 (deadline) → FIN-001 (meal limit) → approval. The anomaly check only sends claims to manager_review, never refuses them. When should it run?

**A.** Before FIN-008 and FIN-003: if anomaly is found, go to manager_review immediately  
**B.** After FIN-008 and FIN-003: if either refused the claim, keep that refusal; otherwise check for anomaly  
**C.** After all three rules: only check for anomaly if the claim would otherwise be approved  
**D.** Between FIN-003 and FIN-001: check anomaly after deadline but before meal limit  

**Recommended:** B — The anomaly check should not hide a duplicate or a late claim. If FIN-008 or FIN-003 refuses the claim, that refusal stands. Otherwise, if the anomaly check finds something suspicious, the claim goes to manager_review instead of being decided by FIN-001.

[Answer]: B

---

## Q2: What counts as "within 7 days"?

The rule says "another claim from the same vendor within 7 days of this claim's expense date". How should we interpret that window?

**A.** Claims separated by 1–6 days trigger the check; exactly 7 days does not  
**B.** Claims separated by 1–7 days trigger the check; 8 or more days does not  
**C.** Only future dates within 7 days (the earlier claim is after this one)  
**D.** Only past dates within 7 days (the earlier claim is before this one)  

**Recommended:** B — The window includes both directions: if another claim from the same vendor is within 7 days before or after this claim's expense_date, that's suspicious. A gap of exactly 7 days counts; 8 days does not.

[Answer]: B

---

## Q3: Should the anomaly check create a new rule ID?

The existing checks are FIN-001, FIN-003, FIN-008. Should the anomaly check be recorded with a new ID such as FIN-009, or added to an existing one?

**A.** New rule ID: FIN-009 "Frequent vendor pattern"  
**B.** Add to FIN-008 as a second duplicate check  
**C.** No rule ID: record it as a desk check without an ID  
**D.** New rule ID: FIN-ANOM "Anomaly detection"  

**Recommended:** A — This is a separate business rule with its own purpose (catching suspicious patterns, not duplicates). Give it FIN-009 and a descriptive name such as "Frequent vendor pattern" or "Same vendor within 7 days".

[Answer]: A

---

## Q4: What should the check's "checked" field say?

Each check has a "checked" field that explains in plain words what was compared. What should the anomaly check say?

**A.** "Same vendor within 7 days: found" or "Same vendor within 7 days: not found"  
**B.** "Vendor {vendor} claimed on {date1} and {date2}, {N} days apart"  
**C.** "Earlier claims from {vendor}: {count} within 7 days" (even if zero)  
**D.** "Anomaly score: {score}" (a number)  

**Recommended:** A — Keep it simple and consistent with the other checks' style. The "checked" field states what was looked for and whether it was found, without listing every earlier claim.

[Answer]: A

---

## Q5: If multiple earlier claims match, should we report all of them or just one?

An employee might have three claims from the same vendor within 7 days. Should the check record all three dates, or just report that at least one was found?

**A.** Report only that an anomaly was found (passed: False), without listing dates  
**B.** List every matching earlier claim's date in the "checked" field  
**C.** Report only the closest earlier claim (smallest gap)  
**D.** Count them: "3 earlier claims from this vendor within 7 days"  

**Recommended:** A — The check's purpose is to flag for a person to review. Listing every date makes the "checked" field long and doesn't change the outcome. Keep it simple: anomaly found or not found.

[Answer]: A

---

## Assumptions

Based on the task and rules, I am assuming:

1. **The anomaly check is added as a fourth rule** in `decide_claim()`, after FIN-001, FIN-003 and FIN-008 are already recorded in the checks list.

2. **Vendor normalization uses the existing `_norm_vendor()` function**, so "Cafe Aroma", "CAFE AROMA" and "cafe  aroma" are all the same vendor.

3. **The 7-day window is symmetric**: an earlier claim 3 days before or 5 days after this claim's expense_date both trigger the check.

4. **The function signature and return shape stay the same**: `decide_claim()` still returns `{"decision": ..., "decided_by": ..., "checks": [...]}`, and the anomaly check is one more entry in the checks list.

5. **If FIN-008 or FIN-003 already refused the claim, the anomaly check still runs and is recorded** in checks, but the decision stays "refused" with the original decided_by.

6. **If FIN-001 sent the claim to manager_review (over the meal limit), and the anomaly check also finds a problem**, the decision stays "manager_review" and decided_by stays "" — the anomaly is recorded as a second reason.

Do any of these assumptions need clarification or correction?
