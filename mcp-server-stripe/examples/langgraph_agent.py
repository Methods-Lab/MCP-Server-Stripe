"""
LangGraph integration example for mcp-server-stripe.
This demo shows how an agent can use the Stripe tools with a safety human-in-the-loop gate.
"""

from typing import Annotated, TypedDict, Union
from typing import List
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
# Note: You'd use the MCP client to load these tools dynamically in a real app.
# This is a conceptual implementation of the safety loop.

class State(TypedDict):
    messages: Annotated[List[BaseMessage], "add_messages"]

def should_continue(state: State):
    last_message = state["messages"][-1]
    # If the LLM wants to call a destructive tool, it will result in a 
    # ConfirmationRequiredError (which we'd handle in the ToolNode)
    if not last_message.tool_calls:
        return END
    return "tools"

# 1. Define the Graph
workflow = StateGraph(State)

# 2. Add Nodes
# In a real scenario, 'tools' would connect to the MCP server
# tool_node = ToolNode(stripe_mcp_tools)

# 3. Add Edges with Safety Gate
# workflow.add_edge(START, "agent")
# workflow.add_conditional_edges("agent", should_continue)
# workflow.add_edge("tools", "agent")

print("LangGraph implementation would follow this pattern:")
print("1. Agent attempts destructive tool -> Server returns confirmation_token")
print("2. Graph state pauses or asks human for approval")
print("3. Human approves -> Agent calls tool again with token")
