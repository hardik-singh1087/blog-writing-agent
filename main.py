from graph import workflow

if __name__ == "__main__":
    result = workflow.invoke({
        "topic": "Self-Attention",
        "sections": []
    })
    print(result["final"][:800])
