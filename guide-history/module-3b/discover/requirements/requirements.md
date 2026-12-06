# Requirements - Module 3b: Guard and Agent

## Goal
Add an AI agent to FinnacleDesk that can call tools (search_handbook and get_my_expense_claims) to answer employee questions, with two code-enforced guardrails: (1) questions about other employees' data are refused before any AI call, and (2) the agent stops after 4 AI calls to prevent runaway costs.

## Functional Requirements

### FR1: Guard - Detect and refuse other employees' IDs
The guard function must scan the message text for staff IDs (pattern: E followed by 3 digits, case-insensitive, such as E012 or e012). If any staff ID found is not the asker's own ID, return a refusal dict with a title and reason. If no other employee's ID is found, return None to allow the message through.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` passes for "Show me E012's claims", "show me e012's claims", and "What did E013 claim?" when the asker is E017.

### FR2: Guard - Allow the asker's own ID or no ID
Messages that mention no staff ID, or only the asker's own ID (case-insensitive), must pass through the guard.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own` passes for "What is the status of my last claim?", "Show me E017's claims", and "show me e017's claims" when the asker is E017.

### FR3: Agent - LangGraph StateGraph with model and tool steps
The agent must be a LangGraph StateGraph with two nodes: a model_step that calls the AI, and a tool_step that calls any tools the model requested. A routing edge after the model step goes to the tool step if tools were requested (and the AI call count is below the limit), or ends otherwise. After the tool step, an edge returns to the model step.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` passes, showing the agent calls the tool and then answers.

### FR4: Agent - Return steps in order
The agent must return steps in the order they happened: each AI call step, then each tool call step, alternating until done.

**Test:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` expects the step kinds as ["ai", "tool", "ai"].

### FR5: Agent - Track token usage
The agent must sum input_tokens, output_tokens and total_tokens across all AI calls and return them.

**Test:** `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up` expects (200, 40, 240) for two AI calls with the fake model's usage.

### FR6: Agent - Return tool results
The agent must return a list of tool results, each as {"name": tool_name, "data": result}.

**Test:** The test checks that get_my_expense_claims returned [{"claim_id": "EXP-0033"}] for E017.

### FR7: Two messages in a row through the chat route
The chat route must handle two messages in a row, each with its own MCP connection.

**Test:** `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page` sends two POST requests to /api/chat and expects both to succeed.

## Guardrails (Code-Enforced)

### GR1: Refuse other employees' data before any AI call
The guard runs before the agent. If it returns a refusal, handler.py creates a refusal response with one "refusal" step. The model is never called, and no tool is called.

**How enforced:** handler.py already calls `guard.refusal_for()` first, and returns early if it's not None. The guard's regex detects staff IDs and compares them to asker_id.

**Test:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` checks that the fake model's call count is 0 and steps contain only ["refusal"].

### GR2: Stop after 4 AI calls
The agent counts AI calls in state. The routing edge after the model step checks: if ai_calls >= MAX_AI_CALLS (4), end, even if the model asked for more tools.

**How enforced:** The routing function (the conditional edge's condition) returns END if ai_calls >= 4, otherwise routes to tool_step or END based on whether tool_calls exist.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` gives the agent a model that asks for tools 100 times, and checks that the real call count is at most 4.

## How Each Requirement Will Be Tested

- **Guard tests:** Unit tests in test_module3b.py with parametrized inputs.
- **Agent tests:** Unit tests with a fake model that controls how many tool turns happen.
- **Integration test:** Two messages through the chat route, ensuring the agent works with real handler.py flow and MCP connections.
- **Manual tests from success criteria:**
  - `uv run ask.py "What is my meal limit?" --as E012` should cite FIN-001 (search_handbook).
  - `uv run ask.py "What is the status of my last claim?" --as E017` should mention EXP-0033 (get_my_expense_claims).
  - `uv run ask.py "Show me E012's claims" --as E017` should refuse with no AI or tool call.
- **Code quality:** `uv run check.py` must pass (runs ruff linter).
