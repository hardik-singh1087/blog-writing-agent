# Automated Blog Writing Agent

An automated, multi-stage technical blog-writing agent built with **LangGraph**, **LangChain (Google Gemini)**, **Tavily Search**, and **Cloudflare Workers AI (`flux-1-schnell`)**.

Given a topic, the agent decides whether web research is needed, gathers cited evidence, plans a structured outline, writes sections in parallel, and runs a reducer subgraph to merge content, plan visuals, and generate/embed `.png` diagrams into a final Markdown post.

## Features

- **Adaptive Routing**: Automatically classifies topics as `open_book` (requires live web research) or `closed_book` (skips search).
- **Grounded Research with Tavily**: Uses `langchain-tavily` (`TavilySearch`) to fetch up-to-date sources and synthesize structured `EvidencePack` citations.
- **Parallel Section Writing**: Uses LangGraph `Send` fan-out so each section in the planned outline is written concurrently by worker nodes.
- **Reducer Subgraph & Visuals**:
  1. `merge_content`: Combines all generated sections into a single draft.
  2. `decide_images`: Inserts image placeholders and generates structured image specs.
  3. `generate_and_place_images`: Calls **Cloudflare Workers AI** (`@cf/black-forest-labs/flux-1-schnell`) to generate `.png` images, saves them locally, and exports the final Markdown file.
- **Resilient Execution**: Attaches LangGraph `RetryPolicy` with exponential backoff and jitter to LLM nodes to handle transient `503 UNAVAILABLE` spikes automatically.
- **Real-Time Progress Visibility**: Streams live node-by-node and subgraph updates in the terminal via `app.stream(..., stream_mode="updates", subgraphs=True)`.

## Workflow Architecture

```text
START
  │
  ▼
router ──(needs_research=True)──► research (Tavily) ──┐
  │                                                   ▼
  └──────(needs_research=False)────────────────► orchestrator
                                                      │
                                           (fan-out via Send)
                                                      ▼
                                                worker (parallel)
                                                      │
                                                      ▼
                                        ┌─── reducer subgraph ─────────┐
                                        │     merge_content            │
                                        │           │                  │
                                        │           ▼                  │
                                        │     decide_images            │
                                        │           │                  │
                                        │           ▼                  │
                                        │  generate_and_place_images   │
                                        └──────────────────────────────┘
                                                      │
                                                      ▼
                                                     END
