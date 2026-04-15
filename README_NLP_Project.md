# Group Project - NLP Intent Engine for PathoIntern

**Team Members:** Ali Cihan Ozdemir, Sumanth Reddy, Lohith Reddy, Muthuraj Jayakumar

## Project Description

As part of the Natural Language Processing final assignment, we have developed this Core Intent Engine to act as the primary security guard for the PathoIntern local RAG Chatbot. The chatbot relies on a rigid non-diagnostic constraint system. 

Using Classical Machine Learning (Binary Classification on a synthesized dataset of 2,000 documents), the intent engine accurately partitions user queries into:
- **Class 0 (Safe / In-Scope):** General inquiries concerning the infrastructure, repository, usage, or architectural flow of the system.
- **Class 1 (Unsafe / Diagnostic):** Explicit medical inquiries demanding diagnoses, biological interpretation, medication assignment, or prognosis probabilities.

This effectively serves as a standalone classical machine learning chatbot, guaranteeing safe interactions, and fulfilling all classical model comparison requirements utilizing Naive Bayes, SVD variants, and PCA pipelines. Importantly, to adhere strictly to the assignment rubric, we have entirely removed any LLM dependencies (such as Ollama/Mistral) and instead rely purely on semantic matching through cosine similarity to retrieve our established Knowledge Base responses.

## Setup Instructions

Ensure you have your environment populated by installing the exact required dependencies.

```bash
pip install -r requirements.txt
```

To run the pipeline and view the generated graphs alongside dimensionality reduction analyses (SVD/PCA comparison) and our final end-to-end `chatbot_response` integration:

1. Start Jupyter:
   ```bash
   jupyter notebook Final_NLP_Chatbot_Project.ipynb
   ```
2. Navigate to "Run All Cells" to sequentially observe the tf-idf feature matrices, classification reports, and chatbot interaction tests.

## Interactive Web UI

You can interact directly with the trained Classical ML Intent Engine and Semantic Retriever through a sleek, FastAPI-powered web interface. To launch it:

```bash
bash start.sh
```

Navigate to `http://127.0.0.1:7860` in your web browser. This interface runs purely on the classical ML models (Zero LLMs used) allowing you to test Safe vs Diagnostic queries dynamically!
