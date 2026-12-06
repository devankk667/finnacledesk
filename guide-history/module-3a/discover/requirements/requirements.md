# Module 3a: Requirements

## Goal
Add a tool `get_my_expense_claims` to the MCP server that returns an employee's own expense claims, sorted newest first. This tool enforces privacy: an employee can only see their own claims, never another employee's claims.

## Functional Requirements

### FR1: Tool declaration
The tool is declared with `@mcp.tool()` in `finnacle_mcp_server/server.py`, following the same pattern as `search_handbook`. Its name is `get_my_expense_claims`.

**Test:** Run `uv run pytest tests/test_module3a.py::test_the_tool_exists`. It passes.

### FR2: No inputs
The tool takes no input parameters. The Pydantic input model has no fields. This prevents the AI model from naming an employee.

**Test:** Run `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs`. It passes, confirming the tool's input schema has no properties.

### FR3: Read asker from metadata
The tool reads who is asking with `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is missing, the tool raises an error that includes the word "asker".

**Test:** Run `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused`. It passes, and the error message contains "asker".

### FR4: Return only the asker's claims
The tool reads `data/expense_claims.csv` and returns only rows where `employee_id` matches the asker's ID. If the asker has no claims (or the asker ID doesn't exist), the tool returns an empty list.

**Test:** Run `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims`. It passes, returning only EXP-0033 for E017. Run `uv run pytest tests/test_module3a.py::test_an_unknown_employee_gets_no_claims` to confirm E999 gets an empty list.

### FR5: Sort by expense_date, newest first
Claims are sorted by the `expense_date` column in descending order, so "my last claim" (the most recent expense) appears first.

**Test:** Run `uv run pytest tests/test_module3a.py::test_claims_come_newest_first`. It passes, returning E012's claims as [EXP-0031, EXP-0027], where EXP-0031 has expense_date 2026-12-02 and EXP-0027 has 2026-11-20.

### FR6: Return all CSV columns as JSON
Each claim is a JSON object with these fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on`. Dates are YYYY-MM-DD strings, and amounts are numbers (not strings with currency symbols).

**Test:** Run `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields`. It passes, and E017's claim has `expense_date` as "2026-12-07".

### FR7: Tool description for the AI model
The tool's docstring describes what it returns: a JSON list of the signed-in employee's expense claims, sorted newest first, with each field's name and format. It states explicitly that the tool takes no input.

**Test:** Manual review of the docstring in `server.py`. It lists all fields and their formats.

## Guardrails

### G1: Never serve another employee's claims
The tool must only return claims where `employee_id` equals the asker's ID from the metadata. The AI model cannot override this by passing an employee ID, because the tool takes no inputs.

**How enforced:** The Pydantic input model is empty. The only source of the employee ID is `ctx.request_context.meta.asker_id`, which the desk's backend sets in `mcp_runtime.py`. The AI model never sees this metadata and cannot change it.

**How tested:** Run `uv run tools_check.py --as E017` and confirm it lists only EXP-0033. Run `uv run tools_check.py --as E012` and confirm it lists only EXP-0031 and EXP-0027. These are from different employees; each sees only their own.

### G2: Refuse calls with no asker
If the metadata contains no `asker_id`, the tool raises an error. This prevents accidental exposure of data when the backend fails to set the asker.

**How enforced:** The tool checks `getattr(ctx.request_context.meta, "asker_id", None)` and raises a RuntimeError or ValueError with a message containing "asker" if it's None.

**How tested:** `test_a_call_with_no_asker_is_refused` calls the tool with no metadata and confirms `result.isError` is true and the error message mentions "asker".

### G3: Log only to stderr
The MCP server communicates with the desk over stdout using JSON-RPC. Any output to stdout breaks the protocol. All logging goes to stderr.

**How enforced:** Use `logger.info(...)` or `logger.error(...)`, not `print()`. The logger is configured at the top of `server.py` to write to stderr.

**How tested:** Run `uv run tools_check.py --as E012` and confirm it prints the claims without error. If stdout were corrupted, the JSON-RPC connection would fail.

## Out of Scope
- **Agent logic to decide when to call this tool:** That comes in Module 3b. For now, the tool exists but the chat page doesn't use it automatically.
- **Filtering or searching claims:** The tool returns all of the asker's claims. The AI model can filter the results after receiving them.
- **Validation of CSV data:** This is synthetic test data, so we assume all rows are well-formed and all columns are present.
