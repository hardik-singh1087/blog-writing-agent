from pathlib import Path
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.types import Send

from config import llm
from prompts import ORCHESTRATOR_SYSTEM, WORKER_SYSTEM
from schemas import Plan, Task, State


def _extract_text(content) -> str:
    """Normalize LLM response.content (str or list of blocks) into a plain string."""
    if isinstance(content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    return str(content)


def orchestrator_node(state: State) -> dict:
    planner = llm.with_structured_output(Plan)
    plan = planner.invoke([
        SystemMessage(content=ORCHESTRATOR_SYSTEM),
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
    bullets_text = "\n".join(f"- {b}" for b in task.bullets)

    response = llm.invoke([
        SystemMessage(content=WORKER_SYSTEM),
        HumanMessage(content=(
            f"Blog Title: {plan.blog_title}\n"
            f"Topic: {payload['topic']}\n"
            f"Audience: {plan.audience}\n"
            f"Tone: {plan.tone}\n\n"
            f"Section Title: {task.title}\n"
            f"Section Type: {task.section_type}\n"
            f"Goal: {task.goal}\n"
            f"Target Words: {task.target_words}\n"
            f"Bullets to Cover:\n{bullets_text}"
        ))
    ])
    return {"sections": [_extract_text(response.content)]}


def reducer_node(state: State) -> dict:
    title = state["plan"].blog_title
    body = "\n\n".join(state["sections"])
    final_md = f"# {title}\n\n{body}"

    output_path = Path(f"generated_blogs/{title}.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_md, encoding="utf-8")

    return {"final": final_md}
