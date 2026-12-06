# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for() in guard.py
- [x] Import `re` module for regex pattern matching
- [x] Define the staff ID pattern: `r'\bE\d{3}\b'` (word boundary, E, exactly 3 digits, word boundary)
- [x] Use `re.findall()` with `re.IGNORECASE` to find all staff IDs in the text
- [x] Normalize both found IDs and asker_id to uppercase for comparison
- [x] If any found ID differs from asker_id, return `{"title": "Access denied", "reason": "You can only view your own information."}`
- [x] Otherwise return None

## Step 2: Import dependencies in agent.py
- [x] Import `TypedDict` from typing
- [x] Import `StateGraph, END` from langgraph.graph
- [x] Import `types` from google.genai
- [x] Import model_tools functions: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Import `ClientSession` from mcp

## Step 3: Define State TypedDict in agent.py
- [x] Create State class with TypedDict containing:
  - conversation: list (of Content objects)
  - reply: str
  - steps: list (of step dicts)
  - ai_calls: int
  - input_tokens: int
  - output_tokens: int
  - total_tokens: int
  - tool_results: list (of {"name": str, "data": any})

## Step 4: Implement model_step function in agent.py
- [x] Define async function `model_step(state: State) -> State`
- [x] Get session and asker_id from state (need to store these in state)
- [x] Get tools list with `await list_tools(session)`
- [x] Call the model with `await call_model(state["conversation"], tools)`
- [x] Append the model's Content to state["conversation"]
- [x] Increment state["ai_calls"]
- [x] Add tokens to state["input_tokens"], state["output_tokens"], state["total_tokens"]
- [x] Append ai_step to state["steps"]
- [x] Store result["tool_calls"] temporarily in state (add "pending_tool_calls" field to State)
- [x] Store result["text"] in state["reply"] if it's not empty
- [x] Return updated state

## Step 5: Implement tool_step function in agent.py
- [x] Define async function `tool_step(state: State) -> State`
- [x] Get session, asker_id, and pending_tool_calls from state
- [x] For each tool call in pending_tool_calls:
  - Try to call the tool with `await call_tool(session, call.name, call.args, asker_id)`
  - Catch exceptions and store as the result
  - Append {"name": call.name, "data": result} to state["tool_results"]
  - Append tool_step to state["steps"]
- [x] Create tool_reply Content with all (call, result) pairs
- [x] Append tool_reply Content to state["conversation"]
- [x] Clear pending_tool_calls from state
- [x] Return updated state

## Step 6: Implement routing function after model_step
- [x] Define function `route_after_model(state: State) -> str`
- [x] If state["ai_calls"] >= MAX_AI_CALLS, return END
- [x] Elif state.get("pending_tool_calls"), return "tool_step"
- [x] Else return END

## Step 7: Build and compile the StateGraph in agent.py
- [x] Update State TypedDict to include session and asker_id fields, plus pending_tool_calls
- [x] Create StateGraph instance with State
- [x] Add node "model_step" with model_step function
- [x] Add node "tool_step" with tool_step function
- [x] Set entry point to "model_step"
- [x] Add conditional edge from "model_step" with route_after_model function
- [x] Add edge from "tool_step" back to "model_step"
- [x] Compile the graph

## Step 8: Implement answer() function in agent.py
- [x] Define async function signature (already exists)
- [x] Create initial state with:
  - conversation: [types.Content(role="user", parts=[types.Part(text=text)])]
  - reply: ""
  - steps: []
  - ai_calls: 0
  - input_tokens, output_tokens, total_tokens: 0
  - tool_results: []
  - session: session
  - asker_id: asker_id
  - pending_tool_calls: []
- [x] Invoke the compiled graph with initial state
- [x] Extract final state from result
- [x] Return dict with reply, steps, ai_calls, tokens, and tool_results

## Step 9: Clean up and format
- [x] Remove the NotImplementedError from both functions
- [x] Ensure all imports are at the top
- [x] Check that MAX_AI_CALLS = 4 is used correctly
- [x] Verify function signatures match the given files' expectations
