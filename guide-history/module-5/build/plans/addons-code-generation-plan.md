# Code Generation Plan — Module 5 Addons: Configurable Link Expiry and Decision History

## Step 1: Review the current approvals.py and approval_pages.py
- [x] Read `approvals.py` to understand the current structure, especially `request_approval()`, `decide()`, and the `SCHEMA`
- [x] Read `approval_pages.py` to understand the manager inbox route
- [x] Note the current hardcoded `LINK_HOURS = 48` and how it's used

## Step 2: Implement link_hours() function in approvals.py
- [x] Add `from dotenv import load_dotenv` import at the top
- [x] Add `load_dotenv()` call at module level (after imports, before logger setup)
- [x] Rename `LINK_HOURS = 48` to `DEFAULT_LINK_HOURS = 48`
- [x] Implement `link_hours() -> int` function:
  - [x] Read `os.getenv("APPROVAL_LINK_HOURS", str(DEFAULT_LINK_HOURS)).strip()`
  - [x] Try to parse as `int(raw)`; if ValueError, raise with message "APPROVAL_LINK_HOURS must be a positive whole number"
  - [x] Check if `hours < 1 or hours > 8760`; if true, raise ValueError with message "APPROVAL_LINK_HOURS must be between 1 and 8760"
  - [x] Return the validated integer

## Step 3: Update SCHEMA to add manager_decision_history table
- [x] In the `SCHEMA` multiline string, add after the `approval_requests` table:
  ```sql
  CREATE TABLE IF NOT EXISTS manager_decision_history (
      id         INTEGER PRIMARY KEY AUTOINCREMENT,
      claim_id   TEXT NOT NULL REFERENCES claims(claim_id),
      decision   TEXT NOT NULL CHECK (decision IN ('approve', 'reject')),
      decided_by TEXT NOT NULL,
      decided_at TEXT NOT NULL
  );
  ```

## Step 4: Modify request_approval() to use link_hours()
- [x] Find the line `expires_at = int((issued + timedelta(hours=LINK_HOURS)).timestamp())`
- [x] Change `LINK_HOURS` to `link_hours()` (call the function instead of using the constant)

## Step 5: Modify decide() to log decisions to manager_decision_history
- [x] In the `decide()` function, inside the `if first:` block:
  - [x] After updating `approval_requests`, compute `decided_at = _now().replace(microsecond=0).isoformat()`
  - [x] Execute INSERT into `manager_decision_history`:
    ```sql
    INSERT INTO manager_decision_history (claim_id, decision, decided_by, decided_at)
    VALUES (?, ?, 'manager', ?)
    ```
    with parameters `(claim_id, decision, decided_at)`

## Step 6: Implement decision_history() function in approvals.py
- [x] Add new function `decision_history() -> list[dict]`:
  - [x] Call `ensure_tables()` to create tables if needed
  - [x] Execute query joining manager_decision_history with claims:
    ```sql
    SELECT h.claim_id, h.decision, h.decided_by, h.decided_at,
           c.employee_id, c.vendor, c.amount
    FROM manager_decision_history AS h
    JOIN claims AS c USING (claim_id)
    ORDER BY h.decided_at DESC, h.id DESC
    ```
  - [x] Get employee names from `_employee_names()` (which already exists)
  - [x] For each row, convert to dict and add `entry["employee_name"] = names.get(entry["employee_id"], entry["employee_id"])`
  - [x] Return the list of enriched dicts

## Step 7: Add import and modify manager_inbox() in approval_pages.py
- [x] Add `from html import escape` import at the top
- [x] Find the `manager_inbox()` route function
- [x] In the "no claims waiting" case, change:
    ```python
    return _page("Claims waiting for your decision", "<p>No claims are waiting for your decision.</p>")
    ```
    to:
    ```python
    return _page("Claims waiting for your decision", "<p>No claims are waiting for your decision.</p>"
                 "<p><a href=\"/manager/history\">View decision history</a></p>")
    ```
- [x] At the end of the function (after building items), add link to history:
    ```python
    return _page("Claims waiting for your decision", intro + "".join(items)
                 + "<p><a href=\"/manager/history\">View decision history</a></p>")
    ```

## Step 8: Add /manager/history route in approval_pages.py
- [x] Add new route function after `manager_inbox()`:
    ```python
    @router.get("/manager/history", response_class=HTMLResponse)
    def manager_history():
        entries = approvals.decision_history()
        if not entries:
            body = "<p>No manager decisions have been recorded.</p>"
        else:
            rows = "".join(
                "<tr>"
                f"<td>{escape(entry['decided_at'])}</td>"
                f"<td>{escape(entry['claim_id'])}</td>"
                f"<td>{escape(entry['employee_name'])} ({escape(entry['employee_id'])})</td>"
                f"<td>{escape(entry['vendor'])}</td>"
                f"<td>{escape(entry['decision'].capitalize())}</td>"
                f"<td>{escape(entry['decided_by'])}</td>"
                "</tr>"
                for entry in entries
            )
            body = ("<table><thead><tr><th>When (UTC)</th><th>Claim</th><th>Employee</th>"
                    "<th>Vendor</th><th>Decision</th><th>Recorded by</th></tr></thead>"
                    f"<tbody>{rows}</tbody></table>")
        return _page("Manager decision history", body + "<p><a href=\"/manager\">Back to inbox</a></p>")
    ```

## Step 9: Update .env.example with APPROVAL_LINK_HOURS
- [x] Add a comment line and the parameter after the LangSmith section:
    ```
    # Approval link lifetime for newly issued manager links (1 to 8760 hours; default 48).
    APPROVAL_LINK_HOURS=48
    ```

## Step 10: Run tests for configurable expiry
- [x] Run `uv run pytest tests/test_approval_link_config.py -v` and verify all tests pass
- [x] Quote the summary line showing "X passed"

## Step 11: Run tests for manager history
- [x] Run `uv run pytest tests/test_manager_history.py -v` and verify all tests pass
- [x] Quote the summary line showing "X passed"

## Step 12: Run all tests
- [x] Run `uv run pytest` and verify all tests pass (Module 5 core + 2 addon tests + earlier modules)
- [x] Quote the summary line showing all passed

## Step 13: Run check.py
- [x] Run `uv run check.py` and verify all checks pass
- [x] Quote the final line "✓ All checks passed!"

## Step 14: Manual browser test - Approval and history
- [x] Open `/manager` in a browser
- [x] If claims are waiting, approve one
- [x] Navigate to `/manager/history`
- [x] Verify the decision shows with timestamp, employee name, vendor, and decision
- [x] Go back to inbox and approve another claim
- [x] Return to history and verify both decisions show, newest first

## Step 15: Write a short test report
- [x] Quote the summary line from `uv run pytest tests/test_approval_link_config.py` (config tests passed)
- [x] Quote the summary line from `uv run pytest tests/test_manager_history.py` (history tests passed)
- [x] Quote the summary line from `uv run pytest` (all tests passed)
- [x] Quote the final line from `uv run check.py` (all checks passed)
- [x] Describe the manual browser test results
