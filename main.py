from graph import app

if __name__ == "__main__":
    inputs = {
        "topic": "State of Multimodal LLMs in 2026",
        "sections": [],
        "evidence": [],
    }

    print("🚀 Starting blog workflow...\n")
    final_md = ""
    worker_count = 0

    for namespace, chunk in app.stream(inputs, stream_mode="updates", subgraphs=True):
        prefix = f"[{' > '.join(n.split(':')[0] for n in namespace)}] " if namespace else ""

        for node_name, state_update in chunk.items():
            if node_name == "router":
                print(
                    f"✅ {prefix}router -> mode={state_update.get('mode')}, "
                    f"needs_research={state_update.get('needs_research')}, "
                    f"queries={len(state_update.get('queries', []))}"
                )
            elif node_name == "research":
                print(f"✅ {prefix}research -> gathered {len(state_update.get('evidence', []))} sources")
            elif node_name == "orchestrator":
                plan = state_update.get("plan")
                count = len(plan.tasks) if plan else 0
                title = plan.blog_title if plan else "Untitled"
                print(f"✅ {prefix}orchestrator -> planned {count} sections ('{title}')")
            elif node_name == "worker":
                worker_count += 1
                print(f"   ✍️  {prefix}worker -> completed section {worker_count}")
            elif node_name == "merge_content":
                print(f"✅ {prefix}merge_content -> merged all sections")
            elif node_name == "decide_images":
                print(f"✅ {prefix}decide_images -> planned {len(state_update.get('image_specs', []))} image(s)")
            elif node_name == "generate_and_place_images":
                print(f"✅ {prefix}generate_and_place_images -> saved final blog & images")
            elif node_name == "reducer":
                # Skip duplicate roll-up log from the parent graph
                pass
            else:
                print(f"✅ {prefix}{node_name}")

            if isinstance(state_update, dict) and "final" in state_update:
                final_md = state_update["final"]

    print("\n🎉 Workflow complete! Check generated_blogs/ for your markdown file.")
