# app/agent/graph.py

from langgraph.graph import StateGraph, START, END

from app.agent.state import TripState, MAX_REVISIONS
from app.agent.nodes import weather_node, planner_node, critic_node, finalizer_node


def route_after_critic(state: TripState) -> str:
    """
    Decide: finalize, revise, or give up (max revisions reached).
    """
    if state["approved"] or state.get("revision_count", 0) >= MAX_REVISIONS:
        return "finalize"
    return "revise"
    


def build_graph():
    """
    Assemble the trip planner agent graph.
    """
    builder = StateGraph(TripState)

    # 1. Add nodes
    builder.add_node("weather", weather_node)
    builder.add_node("planner", planner_node)
    builder.add_node("critic", critic_node)
    builder.add_node("finalizer", finalizer_node)

    # 2. Add edges (linear part)
    builder.add_edge(START, "weather")
    builder.add_edge("weather", "planner")
    builder.add_edge("planner", "critic")

    # 3. Conditional edge (the revise loop)
    builder.add_conditional_edges(
        "critic",
        route_after_critic,
        {
            "revise": "planner",
            "finalize": "finalizer",
        },
    )

    # 4. Terminal edge
    builder.add_edge("finalizer", END)

    return builder.compile()