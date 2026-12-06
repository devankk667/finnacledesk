# Module 3a: Audit Trail

## Start, 2026-12-06T10:45:31Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code: `server.py`, `mcp_runtime.py`, test file, data files, and project structure.

**Decision:** Starting Module 3a. This module adds a privacy-critical tool that returns only the asker's expense claims. The key security principle is that the AI model never controls who is queried—that comes from the system metadata only. The pattern is already established in `search_handbook`, which logs the asker. I'll follow that same approach for reading claims from CSV.

## Requirements, 2026-12-06T10:54:25Z
**Student said:** "continue"

**Done:** Prepared six verification questions covering error handling, sorting, date and amount formats, fields to include, and unknown employees. Student approved proceeding with recommended answers (option A for all).

**Decision:** Writing requirements.md with these specifications: tool takes no inputs, reads asker from metadata and raises error if missing, sorts claims by submitted_on descending, returns all CSV columns as-is with dates in YYYY-MM-DD and amounts as numbers, returns empty list for unknown employees.

## Requirements verification questions answered, 2026-12-06T11:08:37Z
**Student said:** "I've answered all the questions. Please continue."

**Done:** Filled in all six question answers. Key decisions: sort by expense_date (not submitted_on), include all CSV columns including empty decided_by values, error message must contain "asker", no inputs from AI model, read CSV fresh on each call.

**Decision:** Answers recorded. Ready to proceed to writing requirements.md.

## Requirements approved, 2026-12-06T11:10:07Z
**Student said:** "approve and continue"

**Done:** Requirements document written and checked against checklist. All four requirements items PASS. Key specifications: tool has no inputs, reads asker from _meta with getattr(), sorts by expense_date descending, returns all CSV columns, raises error with "asker" if no asker_id.

**Decision:** Requirements approved. Moving to Execution Plan stage.

## Execution Plan approved, 2026-12-06T11:11:58Z
**Student said:** "continue"

**Done:** Execution plan written. Only `finnacle_mcp_server/server.py` will change. The plan specifies adding the tool, reading CSV, filtering by asker, sorting by expense_date descending, and all tests to run.

**Decision:** Execution plan approved. Moving to Code Generation Plan stage.

## Code Generation Plan approved, 2026-12-06T11:12:54Z
**Student said:** "continue"

**Done:** Code generation plan written with 9 steps: add empty Pydantic input model, add tool function with docstring, read asker with asker_id_from(ctx), read CSV, filter by asker, sort by expense_date descending, convert amounts to numbers, return JSON, verify implementation.

**Decision:** Code generation plan approved. Moving to Code and Test Run stage.

## Code and Test Run complete, 2026-12-06T11:14:35Z
**Student said:** "continue"

**Done:** Wrote the get_my_expense_claims tool in server.py. All 9 steps checked off. Ran all tests: pytest passed 7/7, tools_check.py confirmed E017 sees only EXP-0033, E012 sees EXP-0031 then EXP-0027 (sorted by expense_date), E999 gets empty list, check.py passed 8/8.

**Decision:** Code and tests complete. Moving to Finish stage.

## Finish approved, 2026-12-06T11:15:19Z
**Student said:** "continue and finish"

**Done:** Student approved after running done checks. Ready to write Finish entry in audit.md, update guide-state.md, stage files, check for keys, and commit.

**Decision:** Proceeding with Finish stage tasks.

## Finish, 2026-12-06T11:15:19Z

**Module 3a Complete**

**What was built:**
Added `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`. The tool returns an employee's own expense claims from CSV, sorted by expense_date newest first. Security enforced: the tool takes no inputs, reads asker from request metadata only, so the AI model cannot access another employee's claims.

**Files changed:**
- `finnacle_mcp_server/server.py`: Added GetMyExpenseClaimsInput (empty Pydantic model), get_my_expense_claims tool function, imported csv module

**Tests passed:**
- `uv run pytest tests/test_module3a.py`: 7 passed
- `uv run tools_check.py --as E017`: Lists only EXP-0033
- `uv run tools_check.py --as E012`: Lists EXP-0031 and EXP-0027 in correct order
- `uv run tools_check.py --as E999`: Returns empty list
- `uv run check.py`: 8/8 checks passed

**Key decisions:**
1. Sort by expense_date (not submitted_on) so "my last claim" means most recent expense
2. Include all CSV columns including empty decided_by for pending claims
3. Error message contains "asker" to pass regression test
4. Read CSV fresh on each call (no caching)

**Out of scope (for Module 3b):**
Agent logic to decide when to call this tool automatically in the chat page.
