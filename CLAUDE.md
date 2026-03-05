# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

**Activate the virtual environment (PowerShell):**
```powershell
.\.venv\Scripts\Activate.ps1
```

**Build the vector index** (must be run from the `src/` directory, or with `src/` on PYTHONPATH):
```bash
cd src && python build_index.py
```

**Run the chat interface:**
```bash
cd src && python chat_rag.py
```

**Run tests:**
```bash
pytest
```

> All `src/` scripts use bare module imports (e.g. `from vector_store import ...`), so they must be run from within the `src/` directory.

## Architecture

This is a local RAG (Retrieval-Augmented Generation) system backed entirely by [Ollama](https://ollama.com/) — no cloud APIs are used.

### Two-phase workflow

1. **Index phase** (`build_index.py`): Load documents → chunk → embed → save to `vector_store.json`
2. **Query phase** (`chat_rag.py`): Load store → embed query → retrieve top-k chunks → build prompt → call Ollama LLM

### Module responsibilities

- `document_loader.py` — reads `.txt`, `.md`, `.pdf`, `.docx` files from the `documents/` directory
- `chunker.py` — splits text into overlapping word-level chunks (`chunk_size=20`, `overlap=5`); the larger commented-out values (`200/50`) are the intended production sizes
- `vector_store.py` — embeds text via `ollama.embeddings(model="llama3.1")`, persists embeddings in `vector_store.json`, and provides multiple search strategies (see below)
- `build_index.py` — orchestrates the full index-build pipeline
- `chat_rag.py` — interactive CLI chat with two modes: `chat_rag()` (basic RAG, uses `mistral`) and `chat_rag_enforcement()` (adds a hard-coded rule-block in the system prompt, uses `llama3.1`)

### Search strategies in `vector_store.py`

| Function | Description |
|---|---|
| `search()` | Cosine similarity + `rule_score()` keyword bonus/penalty (active default) |
| `search_nofilter()` | Pure cosine similarity with a `min_score` threshold |
| `search_rulecompliant()` | Pre-filters chunks by asking the LLM whether each chunk violates rules (slow) |

### Models required (via Ollama)
- `llama3.1` — embeddings and rule-enforcement chat
- `mistral` — basic RAG chat

### Key files / paths
- `documents/` — source documents to index (supports `.txt`, `.md`, `.pdf`, `.docx`); subdirectory `documents/archive/` is not recursed
- `vector_store.json` — generated file, written to the working directory when `build_index.py` runs
