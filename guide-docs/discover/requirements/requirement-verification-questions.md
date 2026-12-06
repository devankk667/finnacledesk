# Requirement Verification Questions - Module 3b

## Question 1: Staff ID detection pattern
When detecting staff IDs in messages, should the guard match only the exact pattern E followed by digits (like E012, e017), or should it also catch variations like "employee 012" or "staff E-012"?

**Options:**
- A. Match only the pattern E followed by digits (E012, e012), case-insensitive ✓ **[Recommended]**
- B. Also match "employee 012" or "staff 012" without the E prefix
- C. Also match patterns with separators like E-012 or E_012
- D. Other (please describe)

**Why recommended:** The module prompt gives "E012 or e012" as examples, suggesting a simple pattern. The test cases also only show this format. Keeping it simple avoids false positives.

[Answer]: A

---

## Question 2: Multiple staff IDs in one message
If a message mentions multiple staff IDs (for example "Compare E012's claims with E017's claims"), should the guard:

**Options:**
- A. Refuse if ANY staff ID mentioned is not the asker's own ✓ **[Recommended]**
- B. Refuse only if ALL staff IDs mentioned are not the asker's own
- C. Allow it if at least one of the IDs is the asker's own
- D. Other (please describe)

**Why recommended:** The guardrail is "a question about another employee's claims is refused", so any mention of another employee should trigger refusal. This is the safest interpretation.

[Answer]: A

---

## Question 3: Partial staff ID matches
Should "I want E0123 information" be refused when the asker is E017? (E0123 has an extra digit)

**Options:**
- A. Yes, refuse any pattern starting with E followed by digits that isn't the asker's exact ID ✓ **[Recommended]**
- B. No, only refuse exact 4-character patterns (E + 3 digits)
- C. Check both E0123 and E012 as separate IDs
- D. Other (please describe)

**Why recommended:** Standard employee IDs in this system appear to be E + 3 digits (E012, E017). Matching word boundaries ensures E0123 would be caught as a full ID pattern.

[Answer]: A

---

## Question 4: Agent loop behavior when hitting the 4-call limit
When the agent reaches 4 AI calls without getting a final text answer (the model keeps asking for tools), should it:

**Options:**
- A. Stop and return an empty reply ("") ✓ **[Recommended]**
- B. Stop and return a fallback message like "I couldn't complete this in time"
- C. Use the last tool result as the reply
- D. Other (please describe)

**Why recommended:** The test expects `result.get("reply")` which could be empty, and handler.py has a fallback: it replaces empty replies with FINANCE_TEAM_REPLY. This keeps the agent simple.

[Answer]: A

---

## Question 5: Tool call errors
If a tool call fails (raises an exception), should the agent:

**Options:**
- A. Pass the error to the model in tool_reply() and let it decide the next step ✓ **[Recommended]**
- B. Stop immediately and return the error message as the reply
- C. Skip that tool and continue with other tool calls the model requested
- D. Other (please describe)

**Why recommended:** The given model_tools.py already has tool_step() that handles both results and exceptions, and tool_reply() accepts (call, result_or_error) tuples. This follows the existing pattern.

[Answer]: A

---

## Question 6: LangGraph state structure
What fields should the agent's state TypedDict include?

**Options:**
- A. conversation (list), reply (str), steps (list), ai_calls (int), tokens (dict), tool_results (list) ✓ **[Recommended]**
- B. Only the minimum: conversation, reply, steps
- C. Add session and asker_id to state for easy access
- D. Other (please describe)

**Why recommended:** The function must return reply, steps, ai_calls, input/output/total_tokens, and tool_results. Tracking them in state makes accumulation simple and keeps the return statement clean.

[Answer]: A

---

## Assumptions

1. **Staff IDs are always uppercase E followed by exactly 3 digits** in the data, but users may type them in lowercase (e012).

2. **The asker's own ID in a message is not a privacy concern** - "Show me E017's claims" from E017 should be allowed.

3. **The agent will use all available MCP tools** (both search_handbook and get_my_expense_claims), letting the model decide which to call.

4. **LangGraph 1.2.16 StateGraph API** is as documented: nodes for steps, edges for routing, and conditional edges that return the next node's name or END.

5. **The model's Content object must be preserved** - call_model() returns it and it must be appended to the conversation unchanged for Gemini's thought signatures.

6. **Tool calls are processed in a batch** - when the model asks for multiple tools in one turn, all are called before returning to the model.
