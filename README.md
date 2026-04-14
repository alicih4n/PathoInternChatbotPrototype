# PathoIntern Chatbot — Bilingual RAG Prototype

A local-only RAG (Retrieval-Augmented Generation) chatbot prototype for [PathoIntern](https://github.com/muthuacumen/PathoIntern_MVP), a non-diagnostic AI triage assistant for blood smear pathology.

The chatbot answers questions about PathoIntern in **English and French** using semantic retrieval over a curated knowledge base and local LLM generation via Ollama + Mistral-7B. No external API calls — everything runs on your machine.

## Architecture

```
User Question (EN or FR)
    |
    v
[Language Detection] (langdetect)
    |
    v
[Semantic Retrieval] sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2)
    |  - 150 Q&A pairs (75 EN + 75 FR), 8 categories
    |  - Cosine similarity, top-3 retrieval
    |  - Confidence threshold: 0.35
    v
[RAG Generation] Ollama + Mistral-7B (local LLM)
    |  - System prompt enforces non-diagnostic constraint
    |  - Responds in the same language as the query
    v
Response + Confidence Score + Sources
```

**Key properties:**
- Zero external API dependency (no OpenAI, no Claude — fully local)
- Bilingual: English and French (cross-lingual retrieval supported)
- Non-diagnostic constraint enforced via system prompt
- Out-of-scope rejection via confidence threshold
- ~6s average response latency on consumer hardware

## Prerequisites

### 1. Python 3.11+

Download from [python.org](https://www.python.org/downloads/) if not already installed. Verify:

```bash
python --version
```

### 2. Ollama (System-Level Install)

Ollama is a **standalone application**, not a Python package. It runs as a system service that serves LLM models locally. The Python `ollama` package is just an HTTP client that talks to it.

**Install Ollama:**

- **Windows**: Download from [ollama.com/download](https://ollama.com/download) and run the installer.
- **macOS**: `brew install ollama` or download from [ollama.com/download](https://ollama.com/download).
- **Linux**: `curl -fsSL https://ollama.com/install.sh | sh`

**Verify Ollama is running:**

```bash
ollama --version
```

### 3. Pull the Mistral-7B Model

After installing Ollama, pull the Mistral model (~4.1 GB download):

```bash
ollama pull mistral
```

Verify it's available:

```bash
ollama list
```

You should see `mistral` in the output. Ollama must be running in the background when you use the notebooks — it starts automatically on install, but if you need to start it manually:

```bash
ollama serve
```

> **Why Mistral?** Mistral-7B was chosen for its superior French language generation (Mistral AI is a French company). It also runs well on consumer hardware (needs ~4.5 GB RAM).

## Setup

### 1. Clone the Repository

```bash
git clone https://github.com/muthuacumen/Pathointern_Chatbot.git
cd Pathointern_Chatbot
```

### 2. Create a Virtual Environment

A virtual environment isolates the chatbot's Python dependencies from your system Python. Ollama runs separately as a system service — the venv only manages the Python packages.

```bash
python -m venv .venv
```

**Activate it:**

- **Windows (Command Prompt)**:
  ```cmd
  .venv\Scripts\activate
  ```
- **Windows (PowerShell)**:
  ```powershell
  .venv\Scripts\Activate.ps1
  ```
- **macOS / Linux**:
  ```bash
  source .venv/bin/activate
  ```

You should see `(.venv)` in your terminal prompt.

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs `sentence-transformers`, `ollama` (Python client), `langdetect`, `numpy`, `fastapi`, `uvicorn`, `jupyter`, and other dependencies.

### 4. Register the Jupyter Kernel

Register the venv as a Jupyter kernel so notebooks use the correct Python environment:

```bash
python -m ipykernel install --user --name pathointern-chatbot --display-name "PathoIntern Chatbot"
```

### 5. Launch Jupyter

```bash
jupyter notebook
```

When opening a notebook, select the **"PathoIntern Chatbot"** kernel (Kernel > Change Kernel) to ensure all packages are available.

## Notebooks

Run the notebooks **in order** — each builds on artifacts from the previous one.

| # | Notebook | What It Does | Depends On |
|---|----------|-------------|------------|
| 1 | `01_knowledge_base_retrieval.ipynb` | Loads the bilingual KB, embeds all Q&A pairs, validates retrieval quality (same-language, cross-lingual, paraphrase robustness, confidence thresholds). Saves `kb_embeddings.npz` and `retrieval_index.json`. | Nothing (run first) |
| 2 | `02_ollama_rag_generation.ipynb` | Connects retrieval to Ollama/Mistral for full RAG responses. Tests bilingual generation, non-diagnostic constraint enforcement, out-of-scope rejection, and conversation quality. Saves `chatbot_config.json`. | Notebook 1 artifacts + Ollama running |
| 3 | `03_full_pipeline_evaluation.ipynb` | Comprehensive evaluation: latency profiling, retrieval accuracy matrix, response quality scoring, stress testing, failure mode analysis. | Notebook 1 artifacts + Ollama running |
| 4 | `04_interactive_demo.ipynb` | Launches a web-based chat UI at `http://127.0.0.1:7860` with confidence badges, source attribution, and language detection. | Notebook 1 artifacts + Ollama running |

### First-Time Note

Notebook 1 downloads the `paraphrase-multilingual-MiniLM-L12-v2` model (~420 MB) on first run. Subsequent runs load from cache.

## Data Files

| File | Description |
|------|-------------|
| `data/knowledge_base_en.json` | 75 English Q&A pairs across 8 categories |
| `data/knowledge_base_fr.json` | 75 French Q&A pairs across 8 categories |
| `data/kb_embeddings.npz` | Precomputed embedding matrices (generated by Notebook 1) |
| `data/retrieval_index.json` | Question/answer/metadata index (generated by Notebook 1) |
| `data/chatbot_config.json` | Model and threshold configuration (generated by Notebook 2) |

## Knowledge Base Categories

The knowledge base covers 8 categories about PathoIntern:

1. **project_overview** — What PathoIntern is, its mission, vision, and non-diagnostic constraint
2. **research** — The 4 peer-reviewed papers supporting the approach
3. **architecture** — Tech stack, backend structure, database, deployment
4. **data_processing** — Image upload, embedding generation, data pipeline
5. **scoring_system** — Anomaly detection, criticality scoring, triage tiers, verdicts
6. **user_management** — Accounts, roles, authentication, permissions
7. **team** — Team members and their responsibilities
8. **phases_roadmap** — Phase 1 (MVP), Phase 2 (WSI), branching strategy

See [`chatbot_knowledge.md`](chatbot_knowledge.md) for the full Q&A reference.

## Troubleshooting

### "Connection refused" or "Ollama not found"

Ollama must be running as a background service. Start it manually:

```bash
ollama serve
```

Then in a separate terminal, verify with:

```bash
ollama list
```

### "Model not found: mistral"

You need to pull the model first:

```bash
ollama pull mistral
```

### ModuleNotFoundError for `sentence_transformers` or `ollama`

You're likely running the notebook with the wrong kernel. In Jupyter:
1. Go to **Kernel > Change Kernel**
2. Select **"PathoIntern Chatbot"**

If the kernel isn't listed, register it:

```bash
python -m ipykernel install --user --name pathointern-chatbot --display-name "PathoIntern Chatbot"
```

### Notebook 4 demo page not loading

The demo server runs at `http://127.0.0.1:7860`. If the page doesn't open automatically, navigate there manually. The server runs as long as the notebook kernel is alive — use **Kernel > Restart** to stop it.

### Slow first run

The first run of Notebook 1 downloads the sentence-transformers model (~420 MB). The first Ollama response also takes longer as the model loads into memory. Subsequent calls are faster.

## Related

- **PathoIntern MVP**: [github.com/muthuacumen/PathoIntern_MVP](https://github.com/muthuacumen/PathoIntern_MVP) — the main application (FastAPI + Next.js + PostgreSQL + CTransPath)
- **Knowledge Base Reference**: [`chatbot_knowledge.md`](chatbot_knowledge.md) — all Q&A pairs in readable format
