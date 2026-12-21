from graph import workflow

if __name__ == "__main__":
    result = workflow.invoke({
        "topic": "How to make Pizza",
        "sections": []
    })
    print(result["final"][:800])
