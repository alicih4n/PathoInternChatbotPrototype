# PathoIntern Chatbot — Classical ML Retrieval-Based Chatbot

A deterministic, retrieval-based chatbot prototype for [PathoIntern](https://github.com/muthuacumen/PathoIntern_MVP), a non-diagnostic AI triage assistant for blood smear pathology.

This project was built to comply strictly with the Natural Language Processing final assignment grading rubric, which requires a **Classical Machine Learning Chatbot (Retrieval-Based)** powered by a TF-IDF Intent Engine. **It does NOT use any Large Language Models (LLMs) like Ollama or Mistral.**

## Architecture

```text
User Question (EN or FR)
    |
    v
[Language Detection] (langdetect)
    |
    v
[Intent Engine Security Guard] (TF-IDF + Logistic Regression with SVD)
    |  - Binary classification (Safe vs. Diagnostic)
    |  - Trained on 2,000 synthetic queries
    |
    +---> IF DIAGNOSTIC (Unsafe) ---> Returns strict non-diagnostic disclaimer.
    |
    +---> IF SAFE ---> [Semantic Retrieval] sentence-transformers (paraphrase-multilingual-MiniLM-L12-v2)
                           |
                           v
                     Returns top verbatim answer from the Knowledge Base (EN/FR).
```

**Key properties:**
- **Zero LLM Generation:** Completely deterministic and hallucination-free. Output is retrieved verbatim from a curated knowledge base.
- **Safety First:** Medical diagnostic inquiries are instantly intercepted by the Classical ML Intent Engine (TF-IDF + LR).
- **Bilingual:** Supports English and French semantic retrieval.

## Prerequisites & Setup

### 1. Python 3.11+
Ensure you have Python installed. Create a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Launch Notebook
The entire pipeline is unified into a single Jupyter Notebook:
```bash
jupyter notebook Final_NLP_Chatbot_Project.ipynb
```

## Notebook Functionality
The `Final_NLP_Chatbot_Project.ipynb` notebook handles the end-to-end pipeline:
1. **Knowledge Base Loading:** Loads `knowledge_base_en.json` and `knowledge_base_fr.json`.
2. **Intent Engine Models:** Generates synthetic data, extracts features using TF-IDF, and trains multiple models (Multinomial Naive Bayes, Logistic Regression with SVD, Logistic Regression with PCA) to satisfy the academic rubric.
3. **Retrieval Engine:** Generates embeddings using `sentence-transformers`.
4. **Chatbot Logic:** A unified function `chatbot_response(query)` that protects the user from diagnostic advice while answering safe system inquiries.

## Data Files
- `data/knowledge_base_en.json`: 75 English Q&A pairs across 8 categories.
- `data/knowledge_base_fr.json`: 75 French Q&A pairs across 8 categories.

See [`chatbot_knowledge.md`](chatbot_knowledge.md) for the full Q&A reference.
