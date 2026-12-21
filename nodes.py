from pathlib import Path
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.types import Send

from config import llm
from schemas import Plan, Task, State


def orchestrator_node(state: State) -> dict:
    planner = llm.with_structured_output(Plan)
    plan = planner.invoke([
        SystemMessage(content="Create a blog plan with 5 to 7 sections on the following topic."),
        HumanMessage(content=f"Topic: {state['topic']}")
    ])
    return {"plan": plan}




def fanout(state: State):
    return [
        Send("worker", {
            "task": task,
            "topic": state["topic"],
            "plan": state["plan"]
        })
        for task in state["plan"].tasks
    ]


def worker_node(payload: dict) -> dict:
    task: Task = payload["task"]
    plan: Plan = payload["plan"]

    response = llm.invoke([
        SystemMessage(content="Write one clean Markdown section. Return ONLY the section content."),
        HumanMessage(content=(
            f"Blog Title: {plan.blog_title}\n"
            f"Topic: {payload['topic']}\n"
            f"Section Title: {task.title}\n"
            f"Description: {task.brief}"
        ))
    ])

    if isinstance(response.content, list):
        section_text = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in response.content
        )
    else:
        section_text = str(response.content)

    return {"sections": [section_text]}



def reducer_node(state: State) -> dict:
    title = state["plan"].blog_title
    body = "\n\n".join(state["sections"])
    final_md = f"# {title}\n\n{body}"

    Path("stage1_blog.md").write_text(final_md, encoding="utf-8")
    return {"final": final_md}
