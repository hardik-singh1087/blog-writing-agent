from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy
from langchain_google_genai.chat_models import GoogleAPIError

from schemas import State
from nodes import (
    router_node,
    route_next,
    research_node,
    orchestrator_node,
    fanout,
    worker_node,
    merge_content_node,
    decide_images_node,
    generate_and_place_images_node,
)

# Retry transient Gemini 503s with exponential backoff + jitter
llm_retry = RetryPolicy(
    max_attempts=4,
    initial_interval=2.0,
    backoff_factor=2.0,
    max_interval=30.0,
    jitter=True,
    retry_on=(GoogleAPIError,),
)


def build_reducer_subgraph():
    reducer = StateGraph(State)
    reducer.add_node("merge_content", merge_content_node)
    reducer.add_node("decide_images", decide_images_node, retry_policy=llm_retry)
    reducer.add_node("generate_and_place_images", generate_and_place_images_node)

    reducer.add_edge(START, "merge_content")
    reducer.add_edge("merge_content", "decide_images")
    reducer.add_edge("decide_images", "generate_and_place_images")
    reducer.add_edge("generate_and_place_images", END)
    return reducer.compile()


def build_graph():
    builder = StateGraph(State)

    builder.add_node("router", router_node, retry_policy=llm_retry)
    builder.add_node("research", research_node, retry_policy=llm_retry)
    builder.add_node("orchestrator", orchestrator_node, retry_policy=llm_retry)
    builder.add_node("worker", worker_node, retry_policy=llm_retry)
    builder.add_node("reducer", build_reducer_subgraph())

    builder.add_edge(START, "router")
    builder.add_conditional_edges("router", route_next, ["research", "orchestrator"])
    builder.add_edge("research", "orchestrator")
    builder.add_conditional_edges("orchestrator", fanout, ["worker"])
    builder.add_edge("worker", "reducer")
    builder.add_edge("reducer", END)

    return builder.compile()


app = build_graph()
