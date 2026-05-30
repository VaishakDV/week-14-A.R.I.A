# ARIA — Autonomous Research & Intelligence Assistant

A fully local, privacy-first AI research system that autonomously
searches the web, builds a persistent knowledge base, and answers
questions — all running on your machine with zero cloud dependency.

## Live Demo
Run locally — see setup instructions below.

## What makes ARIA different
- **Fully local** — Ollama + ChromaDB + Gradio, nothing leaves your machine
- **Interactive clarification** — generates 4 research angles before searching
- **Persistent knowledge base** — every research session stored in ChromaDB
- **Anti-hallucination** — refuses to answer when information isn't in the knowledge base
- **Production guardrails** — input validation and output safety

## How it works
1. Enter any research topic
2. ARIA generates 4 specific research angles using local LLM
3. Select an angle or type your own
4. ARIA autonomously searches the web (3-5 queries)
5. Stores all findings in local ChromaDB vector database
6. Synthesises a cited research report
7. Ask follow-up questions from your growing knowledge base

## Architecture

User Input
↓
Guardrails (input validation)
↓
Ollama Llama 3.2 (generates clarifying questions)
↓
Tavily Search API (web search — only external call)
↓
ChromaDB (persistent local vector storage)
↓
Ollama Llama 3.2 (report synthesis + Q&A)
↓
Gradio UI (local web interface)

## What I combined from 14 weeks of learning
- RAG pipeline (Weeks 05-07) — ChromaDB + embeddings
- Autonomous agents (Week 08) — multi-query research loop
- Local LLMs (Week 09) — Ollama for complete privacy
- LLMOps guardrails (Week 13) — production safety
- Gradio deployment (Week 12) — clean web interface

## Tech Stack
- Llama 3.2 via Ollama (local LLM — free, private)
- ChromaDB (local vector database — persistent)
- Tavily Search API (web search — free tier)
- sentence-transformers (local embeddings — free)
- Gradio (web UI)

## Privacy guarantee
The only data that leaves your machine is your search queries
to Tavily. The LLM, vector database, and all stored research
run entirely locally.

## How to run
1. Install Ollama from ollama.com
2. Run: ollama pull llama3.2
3. Clone this repo
4. Create virtual environment and activate it
5. pip install chromadb sentence-transformers tavily-python gradio python-dotenv ollama
6. Create .env with your TAVILY_API_KEY
7. python app.py
8. Open http://127.0.0.1:7860
