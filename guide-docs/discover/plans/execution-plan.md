# Module 3a: Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool at the end of the file, after the comment "Module 3a: add the get_my_expense_claims tool below this line."

**What changes:**
- Add an empty Pydantic input model `GetMyExpenseClaimsInput` with no fields
- Add the `@mcp.tool()` decorated function `get_my_expense_claims`
- The function takes only `ctx: Context` as a parameter
- Read the asker with `asker_id_from(ctx)` helper function
- Raise an error containing "asker" if no asker_id
- Read `data/expense_claims.csv` using Python's csv module
- Filter rows where employee_id matches the asker
- Sort by expense_date descending (newest first)
- Return all columns as JSON
- Log the call to stderr using the logger

## Tests to Run

After writing the code, run these tests in order:

1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass
2. `uv run tools_check.py --as E017` - Should list only EXP-0033
3. `uv run tools_check.py --as E012` - Should list EXP-0031 and EXP-0027
4. `uv run tools_check.py --as E999` - Should show 0 claims
5. `uv run check.py` - All checks must pass

## What Will Not Be Done

- **No changes to given files:** `mcp_runtime.py`, `handler.py`, `tools_check.py`, `data/expense_claims.csv`, `data/employees.csv` remain unchanged
- **No changes to locked tests:** `tests/test_module3a.py` stays exactly as is
- **No agent logic:** The chat page won't automatically use this tool yet - that comes in Module 3b
- **No caching:** Each call reads the CSV fresh
- **No data validation:** We assume the CSV is well-formed synthetic data
- **No additional test files:** The existing tests are sufficient

## Work Units

This module has one unit of work: add the claims tool to the MCP server. The tool follows the same pattern as `search_handbook` but reads CSV data instead of calling a search function.
