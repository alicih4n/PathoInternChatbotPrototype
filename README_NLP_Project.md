# Group Project - NLP Intent Engine for PathoIntern

**Team Members:** Ali Cihan Ozdemir, Sumanth Reddy, Lohith Reddy, Muthuraj Jayakumar

## Project Description

As part of the Natural Language Processing final assignment, we have developed this Core Intent Engine to act as the primary security guard for the PathoIntern local RAG Chatbot. The chatbot relies on a rigid non-diagnostic constraint system. 

Using Classical Machine Learning (Binary Classification on a synthesized dataset of 2,000 documents), the intent engine accurately partitions user queries into:
- **Class 0 (Safe / In-Scope):** General inquiries concerning the infrastructure, repository, usage, or architectural flow of the system.
- **Class 1 (Unsafe / Diagnostic):** Explicit medical inquiries demanding diagnoses, biological interpretation, medication assignment, or prognosis probabilities.

This effectively shields the underlying Mistral LLM from generating localized diagnostic assumptions, guaranteeing safe interactions, and fulfilling all classical model comparison requirements utilizing Naive Bayes, SVD variants, and PCA pipelines.

## Setup Instructions

Ensure you have your environment populated by installing the exact required dependencies.

```bash
pip install scikit-learn pandas seaborn nltk jupyter
```

To run the pipeline and view the generated graphs alongside dimensionality reduction analyses (SVD/PCA comparison):

1. Start Jupyter:
   ```bash
   jupyter notebook Group_Project_NLP_Intent_Engine.ipynb
   ```
2. Navigate to "Run All Cells" to sequentially observe the tf-idf feature matrices and classification reports.
