from langgraph.graph import StateGraph, START, END

from schemas import State
from nodes import orchestrator_node, fanout, worker_node, reducer_node


def build_graph():
    builder = StateGraph(State)

    builder.add_node("orchestrator", orchestrator_node)
    builder.add_node("worker", worker_node)
    builder.add_node("reducer", reducer_node)

    builder.add_edge(START, "orchestrator")
    builder.add_conditional_edges("orchestrator", fanout, ["worker"])
    builder.add_edge("worker", "reducer")
    builder.add_edge("reducer", END)

    return builder.compile()


workflow = build_graph()
