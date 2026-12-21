from graph import app

if __name__ == "__main__":
    result = app.invoke({
        "topic": "State of Multimodal LLMs in 2026",
        "sections": [],
        "evidence": [],
    })
    print(f"Mode: {result.get('mode')} | Needs Research: {result.get('needs_research')}")
    print(f"Sources gathered: {len(result.get('evidence', []))}")
    print(result["final"][:800])
