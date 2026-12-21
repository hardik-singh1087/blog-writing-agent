from langgraph.graph import StateGraph, START, END

from schemas import State
from nodes import (
    router_node,
    route_next,
    research_node,
    orchestrator_node,
    fanout,
    worker_node,
    reducer_node,
)


def build_graph():
    builder = StateGraph(State)

    builder.add_node("router", router_node)
    builder.add_node("research", research_node)
    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("worker", worker_node)
    builder.add_node("reducer", reducer_node)

    builder.add_edge(START, "router")
    builder.add_conditional_edges("router", route_next, ["research", "orchestrator"])
    builder.add_edge("research", "orchestrator")
    builder.add_conditional_edges("orchestrator", fanout, ["worker"])
    builder.add_edge("worker", "reducer")
    builder.add_edge("reducer", END)

    return builder.compile()


app = build_graph()
