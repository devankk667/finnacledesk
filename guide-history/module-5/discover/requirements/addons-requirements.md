# Requirements — Module 5 Addons: Configurable Link Expiry and Decision History

## Goal

Extend Module 5 with two features that improve operational flexibility and accountability:

1. **Configurable Approval Link Expiry:** Allow organizations to set how long approval links are valid (1–8760 hours) via the environment, accommodating different risk tolerances and workflows.

2. **Manager Decision History:** Create an append-only audit trail of manager decisions, with a read-only history page showing what each manager approved or rejected, when, and for which employee.

Together, these ensure the organization can tune approval timeouts to their needs and maintain a complete, immutable record of who decided what.

## Functional Requirements

### FR1: Read and validate APPROVAL_LINK_HOURS configuration
Implement `link_hours() -> int` in `approvals.py` to read the environment variable `APPROVAL_LINK_HOURS`, validate it, and return the number of hours.

**Validation rules:**
- Read from `os.getenv("APPROVAL_LINK_HOURS", "48")` (default is "48" as a string)
- Parse as an integer; if parsing fails, raise `ValueError` with message mentioning "APPROVAL_LINK_HOURS must be a positive whole number"
- Validate range: must be between 1 and 8760 (inclusive); if outside range, raise `ValueError` mentioning "must be between 1 and 8760"
- Return the validated integer

**Why:** Invalid config should be obvious at startup, not discovered later when a manager tries to get a link.

**Test:** Default returns 48. Valid values (24, 72) are accepted. Invalid values (0, -1, abc, 8761) raise ValueError with appropriate messages.

### FR2: Use configured expiry when issuing new links
Modify `request_approval()` in `approvals.py` to call `link_hours()` instead of using the hardcoded `LINK_HOURS` constant.

**Behavior:** When creating a new approval link, compute expiry as `issued + timedelta(hours=link_hours())`.

**Why:** Different deployments have different urgency levels. Urgent claims might use 24-hour links; routine ones 72 hours.

**Test:** When `APPROVAL_LINK_HOURS=72`, newly issued links expire 72 hours from now. When set to 24, they expire 24 hours from now. Existing links keep their original expiry.

### FR3: Create manager_decision_history table
Add a new table schema to `SCHEMA` in `approvals.py`:
```sql
CREATE TABLE IF NOT EXISTS manager_decision_history (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    claim_id   TEXT NOT NULL REFERENCES claims(claim_id),
    decision   TEXT NOT NULL CHECK (decision IN ('approve', 'reject')),
    decided_by TEXT NOT NULL,
    decided_at TEXT NOT NULL
);
```

**Why:** Audit trail must be immutable and append-only. The claims table is live (status changes). The history table is permanent (once written, never changed). This separates current state from historical record.

**Test:** Table is created on first run. Rows can be inserted. No rows are ever deleted or updated.

### FR4: Log manager decisions to history
In `approvals.py` function `decide()`, when `first = True` (a winning decision), insert one row into `manager_decision_history`:
- claim_id: the claim_id from the token
- decision: "approve" or "reject" (from the token)
- decided_by: "manager" (hardcoded for now; future roles may add other values)
- decided_at: timestamp when the decision was recorded (use `_now().replace(microsecond=0).isoformat()`)

**Why:** Only winning decisions are logged. If a manager clicks twice, only the first click creates a history row. The second click returns `first=False` and skips the INSERT.

**Test:** First call to `decide(token)` with a valid token returns `outcome="recorded"` and inserts one row. Second call returns `outcome="already"` and inserts no row. History contains one entry for the claim_id.

### FR5: Implement decision_history() function
Add function `decision_history() -> list[dict]` in `approvals.py` to retrieve all manager decisions newest-first with employee context.

**Query:**
```sql
SELECT h.claim_id, h.decision, h.decided_by, h.decided_at,
       c.employee_id, c.vendor, c.amount
FROM manager_decision_history AS h
JOIN claims AS c USING (claim_id)
ORDER BY h.decided_at DESC, h.id DESC
```

**Enrichment:** For each row, add `employee_name` by looking up `employee_id` in the employees CSV.

**Return:** List of dictionaries, newest-first, with all fields from the query plus employee_name.

**Why:** Managers need context. Knowing "Approved EXP-0035 for Rohan Gupta, Cafe Aroma, ₹1,240" is more useful than just "Approved EXP-0035".

**Test:** New claims with no history return empty list. After deciding a few claims, `decision_history()` returns them in reverse chronological order with employee names and vendor details.

### FR6: Add /manager/history route in approval_pages.py
Implement `manager_history()` route that:
- Calls `approvals.decision_history()` to fetch all decisions
- If empty, shows "No manager decisions have been recorded."
- Otherwise, shows a table with columns: When (UTC), Claim, Employee, Vendor, Decision, Recorded by
- Includes a link back to /manager (inbox)

**HTML table structure:**
- Header: When (UTC), Claim, Employee, Vendor, Decision, Recorded by
- Rows: For each decision, display decided_at, claim_id, employee_name (employee_id), vendor, decision (capitalized), decided_by
- Escape all values for HTML safety (use `escape()` function)
- Link back to inbox at the bottom

**Why:** Managers need visibility into their own decisions. This provides a read-only audit trail they can review.

**Test:** Page is accessible at `/manager/history`. Shows "No decisions" initially. After manager approves a claim, the page shows that decision with correct timestamp, claim ID, employee name, vendor, and decision.

### FR7: Add links to history from inbox pages
In `approval_pages.py`, modify both the manager inbox pages:
- When no claims are waiting, show link to history: "View decision history"
- When claims are waiting, add link at the bottom: "View decision history"

**Why:** Navigation from inbox to history should be obvious and always available.

**Test:** Inbox page (both waiting and no-claims states) includes a link to `/manager/history`.

## Guardrails

**G1: Configuration blocks startup on error.** If `APPROVAL_LINK_HOURS` is invalid, `link_hours()` raises `ValueError`. The app should not start with invalid config.

**G2: Valid range is narrow and sensible.** 1–8760 hours (1 hour to 1 year). Prevents absurd configurations (links valid for 100 years, or 1-minute links).

**G3: History is append-only.** Only winning decisions are logged. Second clicks and failed attempts do not create entries. This keeps the audit trail truthful.

**G4: Timestamps use UTC.** All `decided_at` values are in UTC, never local time. This prevents timezone confusion across deployment regions.

**G5: Employee names are looked up.** The history table stores only employee_id; names are joined from the employees CSV. This avoids data duplication and ensures names stay current.

**G6: Old links keep their original expiry.** If a manager changes `APPROVAL_LINK_HOURS`, links already issued are not affected. Only new links use the new value. This prevents old links from suddenly expiring or staying valid longer than intended.

## How Each Requirement Will Be Tested

- **FR1:** Call `link_hours()` with various `APPROVAL_LINK_HOURS` values; verify default returns 48, valid values are accepted, invalid values raise `ValueError` with correct messages.

- **FR2:** Create a new approval link with `APPROVAL_LINK_HOURS=72`; verify the expiry timestamp is 72 hours from now (within 1 second).

- **FR3:** Verify the table is created by running `SELECT * FROM manager_decision_history` on a fresh database (should return empty result, not table-not-found error).

- **FR4:** Call `approvals.decide(token)` twice with the same token; verify first call inserts a history row, second call inserts nothing. History contains exactly one row for that claim.

- **FR5:** Call `approvals.decision_history()` after deciding a few claims; verify the list is non-empty, sorted newest-first, and each entry has claim_id, decision, employee_name, vendor, decided_at.

- **FR6:** Open `/manager/history` in a browser or test client; verify it shows the HTML page with a table (if decisions exist) or "No decisions" message (if empty). Verify the link back to `/manager` works.

- **FR7:** Open `/manager` and `/manager?` (no waiting claims) in a browser; verify both show a link to `/manager/history`.

## Learning Points

This addon teaches two operational principles:

1. **Configuration over hard-coding:** Different organizations have different needs. By making the timeout configurable in the environment, the desk can be deployed in different risk contexts without code changes.

2. **Audit trails are immutable:** Recording only winning decisions in an append-only table ensures the history cannot be altered or rewritten. This creates accountability: "Here is proof that on 2026-12-07 at 10:15:30 UTC, the manager approved claim EXP-0035."

Together, these ensure the organization can operate flexibly while maintaining a trustworthy record of decisions.
