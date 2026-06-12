from langgraph.graph import StateGraph, START, END
from backend.app.agents.state import AgentState
from backend.app.agents.nodes import (
    initialize_state,
    reason_node,
    tool_node,
    observation_node,
    decision_node,
    finalize_node
)

# 1. Initialize StateGraph using AgentState schema
workflow = StateGraph(AgentState)

# 2. Register Nodes
workflow.add_node("initialize", initialize_state)
workflow.add_node("reason", reason_node)
workflow.add_node("tool", tool_node)
workflow.add_node("observation", observation_node)
workflow.add_node("finalize", finalize_node)

# 3. Configure Static Transitions
workflow.add_edge(START, "initialize")
workflow.add_edge("initialize", "reason")
workflow.add_edge("tool", "observation")
workflow.add_edge("observation", "reason")
workflow.add_edge("finalize", END)

# 4. Configure Conditional Routing Edge (ReAct Router Loop)
# After the reasoning node runs, decision_node determines whether to continue
# executing tools (routes to 'tool') or exit (routes to 'finalize').
workflow.add_conditional_edges(
    "reason",
    decision_node,
    {
        "reason": "tool",
        "finalize": "finalize"
    }
)

# 5. Compile CompiledGraph workflow instance
agent_graph = workflow.compile()
