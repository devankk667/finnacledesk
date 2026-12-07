# Execution Plan — Module 5 Addons: Configurable Link Expiry and Decision History

## Files to change

### 1. `.env.example` (modify)
Add the new configuration parameter with documentation:
```
# Approval link lifetime for newly issued manager links (1 to 8760 hours; default 48).
APPROVAL_LINK_HOURS=48
```

### 2. `approvals.py` (modify)
- Import `os` and `load_dotenv` to read environment variables
- Call `load_dotenv()` at module level to load .env file
- Rename `LINK_HOURS = 48` to `DEFAULT_LINK_HOURS = 48` (constant reference for the default)
- Add `link_hours() -> int` function: read `APPROVAL_LINK_HOURS` from env, validate (1–8760 range), raise ValueError if invalid
- Update `SCHEMA` with new `manager_decision_history` table definition
- Modify `request_approval()` to call `link_hours()` instead of using `LINK_HOURS` constant
- Modify `decide()` function to insert a row into `manager_decision_history` when `first = True`
- Add `decision_history() -> list[dict]` function to retrieve all decisions newest-first with employee context

### 3. `approval_pages.py` (modify)
- Import `escape` from html module for HTML-safe output
- Modify `manager_inbox()` route to add link to `/manager/history` (both when no claims waiting and when claims exist)
- Add new route `@router.get("/manager/history", response_class=HTMLResponse)` function `manager_history()` that:
  - Calls `approvals.decision_history()`
  - If empty, displays "No manager decisions have been recorded."
  - If not empty, builds an HTML table with columns: When (UTC), Claim, Employee, Vendor, Decision, Recorded by
  - Includes back link to `/manager` (inbox)

## Tests to run

- `uv run pytest tests/test_approval_link_config.py` — must pass all tests for configurable expiry
- `uv run pytest tests/test_manager_history.py` — must pass all tests for decision history
- `uv run pytest` — must pass all tests (including Module 5 core and earlier modules)
- `uv run check.py` — must pass every line
- Manual browser test: Open `/manager`, approve a claim, navigate to `/manager/history`, verify decision shows with timestamp and employee name
- Manual browser test: Try to approve the same claim again; verify second click does nothing and history still has one entry

## What will not be done

- No changes to `links.py` (Module 5 core functions stay as-is)
- No changes to other files (claims_store.py, handler.py, etc.)
- No deletion or modification of approval_requests table (keep the original structure)
- No export functionality for history (read-only page only)
- No filtering or search on the history page (show all decisions, newest-first)
