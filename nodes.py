import time
from pathlib import Path
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_community.tools import DuckDuckGoSearchResults
from langgraph.types import Send

from config import llm
from prompts import (
    ROUTER_SYSTEM,
    RESEARCH_SYSTEM,
    ORCHESTRATOR_SYSTEM,
    WORKER_SYSTEM,
    IMAGE_EDITOR_SYSTEM,
)
from schemas import (
    Plan,
    Task,
    RouterDecision,
    EvidencePack,
    GlobalImagePlan,
    State,
)
from image_utils import generate_image_bytes

def _extract_text(content) -> str:
    """Normalize LLM response.content (str or list of blocks) into a plain string."""
    if isinstance(content, list):
        return "".join(
            block.get("text", "") if isinstance(block, dict) else str(block)
            for block in content
        )
    return str(content)


def router_node(state: State) -> dict:
    router = llm.with_structured_output(RouterDecision)
    decision = router.invoke([
        SystemMessage(content=ROUTER_SYSTEM),
        HumanMessage(content=f"Topic: {state['topic']}")
    ])
    return {
        "needs_research": decision.needs_research,
        "mode": decision.mode,
        "queries": decision.queries,
    }


def route_next(state: State) -> str:
    return "research" if state["needs_research"] else "orchestrator"


def research_node(state: State) -> dict:
    search_tool = DuckDuckGoSearchResults(
        max_results=5,
        output_format="list",
        backend="duckduckgo",
    )
    raw_results = []

    for q in state.get("queries", []):
        try:
            res = search_tool.invoke(q)
            if isinstance(res, list):
                raw_results.extend(res)
            else:
                raw_results.append(res)
        except Exception as e:
            print(f"DuckDuckGo search failed for '{q}': {e}")

    synthesizer = llm.with_structured_output(EvidencePack)
    pack = synthesizer.invoke([
        SystemMessage(content=RESEARCH_SYSTEM),
        HumanMessage(content=f"Raw search results:\n{raw_results}")
    ])
    return {"evidence": pack.items}



def orchestrator_node(state: State) -> dict:
    planner = llm.with_structured_output(Plan)
    evidence_text = "\n".join(
        f"- {item.title} ({item.url}): {item.snippet}"
        for item in state.get("evidence", [])
    ) or "None (closed-book topic)"

    plan = planner.invoke([
        SystemMessage(content=ORCHESTRATOR_SYSTEM),
        HumanMessage(content=f"Topic: {state['topic']}\n\nEvidence:\n{evidence_text}")
    ])
    return {"plan": plan}


def fanout(state: State):
    return [
        Send("worker", {
            "task": task,
            "topic": state["topic"],
            "plan": state["plan"],
            "evidence": state.get("evidence", []),
        })
        for task in state["plan"].tasks
    ]


def worker_node(payload: dict) -> dict:
    task: Task = payload["task"]
    plan: Plan = payload["plan"]
    evidence = payload.get("evidence", [])

    bullets_text = "\n".join(f"- {b}" for b in task.bullets)
    evidence_text = "\n".join(
        f"- [{item.title}]({item.url}): {item.snippet}"
        for item in evidence
    ) or "No external evidence."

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
            f"Requires Code: {task.requires_code} | Requires Citation: {task.requires_citation}\n"
            f"Bullets to Cover:\n{bullets_text}\n\n"
            f"Available Evidence:\n{evidence_text}"
        ))
    ])
    return {"sections": [_extract_text(response.content)]}



def merge_content_node(state: State) -> dict:
    title = state["plan"].blog_title
    body = "\n\n".join(state["sections"])
    return {"merged_md": f"# {title}\n\n{body}"}


def decide_images_node(state: State) -> dict:
    editor = llm.with_structured_output(GlobalImagePlan)
    img_plan = editor.invoke([
        SystemMessage(content=IMAGE_EDITOR_SYSTEM),
        HumanMessage(content=state["merged_md"]),
    ])
    return {
        "md_with_placeholders": img_plan.md_with_placeholders,
        "image_specs": img_plan.images,
    }


def generate_and_place_images_node(state: State) -> dict:
    final_md = state["md_with_placeholders"]
    img_dir = Path("generated_blogs/images")
    img_dir.mkdir(parents=True, exist_ok=True)

    specs = state.get("image_specs", [])
    for idx, spec in enumerate(specs):
        if idx > 0:
            # Pollinations free classic endpoint allows 1 image per 45 seconds per IP
            print("Waiting 46s for Pollinations rate limit before next image...")
            time.sleep(46)

        img_path = img_dir / spec.filename
        try:
            print(f"Generating {spec.filename} via Pollinations.ai...")
            img_bytes = generate_image_bytes(spec.prompt)
            img_path.write_bytes(img_bytes)
            final_md = final_md.replace(
                spec.placeholder,
                f"![{spec.filename}](images/{spec.filename})",
            )
            print(f"Saved image: {img_path}")
        except Exception as e:
            print(f"Image generation failed for {spec.filename}: {e}")
            final_md = final_md.replace(spec.placeholder, "")

    title = state["plan"].blog_title.replace("/", "-")
    output_path = Path(f"generated_blogs/{title}.md")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(final_md, encoding="utf-8")
    return {"final": final_md}

