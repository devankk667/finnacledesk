# Execution Plan - Module 3b

## Files to Change

### 1. guard.py
**What:** Implement `refusal_for(text, asker_id)` function.

**How:** Use a regex to find all staff IDs in the text (pattern: `\bE\d{3}\b`, case-insensitive). Check if any ID found is different from the asker_id (after normalizing both to uppercase). If yes, return `{"title": "...", "reason": "..."}`. If no other employee's ID is found, return None.

**Why this order:** The guard must work before the agent, and it's simpler (no LangGraph, no async).

---

### 2. agent.py
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph.

**How:**
- Define a `State` TypedDict with: conversation (list of Content objects), reply (str), steps (list), ai_calls (int), input_tokens/output_tokens/total_tokens (int), tool_results (list).
- Create a StateGraph with two nodes: `model_step` and `tool_step`.
- **model_step:** Calls `call_model()`, appends the model's Content to conversation, increments ai_calls, adds tokens, appends an ai_step, and stores tool_calls and reply text in state.
- **tool_step:** For each tool call, calls `call_tool()`, collects results, appends tool_results and tool_step entries, creates a tool_reply Content, and appends it to conversation.
- **Routing edge after model_step:** If ai_calls >= MAX_AI_CALLS (4), go to END. Else if tool_calls exist, go to tool_step. Else go to END.
- **Edge after tool_step:** Always go back to model_step.
- Compile the graph and invoke it with initial state (conversation starts with the user's message).
- Return the final state as a dict.

**Why this order:** The agent depends on understanding the guard's shape, and it's the main deliverable.

---

## Tests to Write

No new test files. The locked test file `tests/test_module3b.py` has all the tests we need:
- Guard tests: parametrized tests for refusal and pass-through cases.
- Agent tests: fake model tests for tool calls, step order, token counting, and 4-call limit.
- Integration test: two messages through the chat route.

---

## What We Will NOT Do

1. **Conversation memory:** The agent starts each message with a fresh conversation. Multi-turn memory is in the full build.
2. **Questions back to the user:** If the model needs clarification, it answers with what it has. Interactive clarification is in the full build.
3. **YAML allow-list:** No configuration file for which employees can ask about which others. All employees can only ask about themselves.
4. **Custom error messages per tool:** Tool errors are passed to the model as-is.
5. **Streaming responses:** The agent returns the full reply after all steps complete.

---

## Summary

**Two files change:** guard.py and agent.py.

**One unit of work:** Add the guard regex check and the LangGraph agent loop.

**Tests:** All existing in test_module3b.py, plus manual tests via ask.py and check.py.
