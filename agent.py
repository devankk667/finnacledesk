"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class State(TypedDict):
    """The agent's state, tracking the conversation and accumulated results."""
    conversation: list  # list of types.Content objects
    reply: str
    steps: list
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list
    session: ClientSession
    asker_id: str
    pending_tool_calls: list  # tool calls the model just requested


async def model_step(state: State) -> State:
    """Call the AI model with the current conversation and available tools."""
    session = state["session"]
    
    # Get available tools
    tools = await list_tools(session)
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Append the model's Content to the conversation (must preserve it unchanged)
    state["conversation"].append(result["content"])
    
    # Increment AI call count
    state["ai_calls"] += 1
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add an AI step
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Store tool calls if the model requested any
    state["pending_tool_calls"] = result["tool_calls"]
    
    # Store the reply text if present (non-empty)
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def tool_step(state: State) -> State:
    """Execute the tools the model requested."""
    session = state["session"]
    asker_id = state["asker_id"]
    tool_calls = state["pending_tool_calls"]
    
    # Collect results for all tool calls
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(session, call.name, call.args, asker_id)
            # Add to tool_results list
            state["tool_results"].append({"name": call.name, "data": result})
        except Exception as e:
            result = e
        
        seconds = round(time.time() - start, 2)
        calls_and_results.append((call, result))
        state["steps"].append(make_tool_step(call.name, result, seconds))
    
    # Create the tool reply Content and append to conversation
    state["conversation"].append(tool_reply(calls_and_results))
    
    # Clear pending tool calls
    state["pending_tool_calls"] = []
    
    return state


def route_after_model(state: State) -> str:
    """Decide where to go after the model step: tool_step, or END."""
    # Stop if we've reached the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return END
    
    # If the model requested tools, go to tool_step
    if state.get("pending_tool_calls"):
        return "tool_step"
    
    # Otherwise, we're done
    return END


# Build the StateGraph
graph = StateGraph(State)
graph.add_node("model_step", model_step)
graph.add_node("tool_step", tool_step)
graph.set_entry_point("model_step")
graph.add_conditional_edges("model_step", route_after_model)
graph.add_edge("tool_step", "model_step")
agent_graph = graph.compile()


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    # Initial state
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "reply": "",
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
        "pending_tool_calls": [],
    }
    
    # Run the graph
    final_state = await agent_graph.ainvoke(initial_state)
    
    # Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
