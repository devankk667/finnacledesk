# Requirements Verification Questions — Module 5 Addons: Link Expiry Configuration & Decision History

Please answer each question. Mark your choice (A, B, C, D, or Other) and fill in the `[Answer]:` line.

---

## Q1: Why should approval link expiry be configurable?

Different organizations have different trust models. What's the main reason to let the desk configure how long links are valid?

**A.** Links that last too long (e.g., 7 days) could allow an old link to be misused if intercepted  
**B.** Links that last too short (e.g., 1 hour) might expire before a manager can respond, forcing them to request new links  
**C.** Different departments might have different urgency: urgent claims could use 24-hour links, routine ones 72-hour links  
**D.** All of the above — it's a business policy that should not be hard-coded  

**Recommended:** D — Organizations have different risk tolerances and workflows. Coding a fixed 48-hour expiry limits flexibility. Making it configurable in the environment respects that different deployments have different needs.

[Answer]: D

---

## Q2: How should invalid APPROVAL_LINK_HOURS values be handled?

A manager might accidentally set `APPROVAL_LINK_HOURS=0` or `APPROVAL_LINK_HOURS=10000`. What should happen?

**A.** Use the default (48 hours) silently and log a warning  
**B.** Raise a ValueError at startup and prevent the app from running  
**C.** Clamp the value to the nearest valid boundary (0 → 1, 10000 → 8760)  
**D.** Accept any value and let links potentially never expire  

**Recommended:** B — Invalid configuration should be obvious and block startup. If a manager fat-fingers the config, they should notice immediately, not discover it later during a crisis. The range 1–8760 (one hour to one year) covers normal business needs.

[Answer]: B

---

## Q3: Why log manager decisions to the database?

If a decision is already recorded in the claims table (status changed from 'manager_review' to 'approved'/'rejected'), why add another table?

**A.** The claims table doesn't have a timestamp of when the decision was made  
**B.** An audit trail should be immutable; appending to a history table is safer than updates  
**C.** Managers might want to see only decisions they made, without looking at all claims  
**D.** Both A and B — claims table records the outcome, history table records when and by whom  

**Recommended:** D — The claims table is a live database: status can change (a human might edit it, a correction flow might reverse it). The history table is append-only: once written, it's permanent. This separates current state from historical record. The timestamp shows when the manager actually clicked, not when the claim was filed.

[Answer]: D

---

## Q4: What should the decision history page show?

A manager opens `/manager/history`. What's the minimum information they should see?

**A.** Just a list of claim IDs they approved/rejected  
**B.** Claim ID, decision (approve/reject), when they decided it, and who the employee was  
**C.** Everything: claim ID, decision, timestamp, employee name, vendor, amount, and "decided by" field  
**D.** Nothing; it's not important  

**Recommended:** C — Managers need context. Seeing "Approved EXP-0035" means nothing without knowing it was a ₹48,000 claim from a new vendor. Including vendor and amount helps managers remember why they made that decision. The "decided_by" field (always 'manager' for now) will be useful later if other roles gain approval power.

[Answer]: C

---

## Q5: Should the history page list decisions oldest-first or newest-first?

**A.** Oldest first (chronological order)  
**B.** Newest first (reverse chronological order, like a news feed)  
**C.** No preference; either is fine  
**D.** Sort by vendor name so similar claims are grouped  

**Recommended:** B — Newest first. Managers checking history want to see "what did I just do?" and "what have I done today?" first. Scrolling to old decisions is less common. This matches social media and email (newest first) so it's familiar.

[Answer]: B

---

## Q6: If a manager tries to approve a claim twice (browser retransmit or accidental double-click), what should the history show?

**A.** Two entries: one for the first decision, one for the failed attempt  
**B.** One entry: only the first decision is logged to history  
**C.** One entry per decision type: show both "approve" attempts (deduplicated)  
**D.** No entries; don't log failed attempts to history  

**Recommended:** B — History should record *what actually happened*. The second click did nothing (the status was already changed, so the UPDATE matched zero rows). The history table should only have one row: the first, winning decision. This keeps the audit trail clean and truthful.

[Answer]: B

---

## Assumptions

Based on the addon features and tests, I am assuming:

1. **The configurable expiry is per-deployment**: The environment variable `APPROVAL_LINK_HOURS` is set when the app starts. All links issued after that use the new value. Old links keep their original expiry (they don't change retroactively).

2. **The range 1–8760 is by design**: 1 hour is the minimum (urgent); 8760 hours = 365 days = 1 year (maximum sensible duration). The app rejects values outside this range at startup.

3. **Decision history is append-only**: Once a decision is logged to `manager_decision_history`, it's never modified or deleted. This creates an audit trail that cannot be altered.

4. **Only winning decisions are logged**: If a manager clicks twice, only the first decision is recorded. Failed attempts (WHERE status != 'manager_review' returns zero rows) don't create history entries.

5. **The "decided_by" field is always 'manager' for now**: Future modules might add other approval sources (a rules engine, a delegation flow). The history table is designed to accommodate that.

6. **The history page is read-only for managers**: Managers view their decisions but cannot edit, delete, or export the history. (Exporting is a nice-to-have but not part of the core addon.)

Do any of these assumptions need clarification or correction?
