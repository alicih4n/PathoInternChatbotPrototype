import nbformat as nbf

nb = nbf.v4.new_notebook()

metadata = {
    "kernelspec": {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    },
    "language_info": {
        "codemirror_mode": {
            "name": "ipython",
            "version": 3
        },
        "file_extension": ".py",
        "mimetype": "text/x-python",
        "name": "python",
        "nbconvert_exporter": "python",
        "pygments_lexer": "ipython3",
        "version": "3.10.12"
    }
}
nb.metadata = metadata

cells = []

# Title
cells.append(nbf.v4.new_markdown_cell('# PathoIntern Chatbot - Master Notebook\n\n**Team Members:** Ali Cihan Ozdemir, Sumanth Reddy, Lohith Reddy, Muthuraj Jayakumar.\n\nThis unified master notebook acts as a complete **Classical Machine Learning Retrieval-Based Chatbot** for the PathoIntern system.\n\nIt performs two primary tasks:\n1. **Intent Engine (Security Guard):** Uses a TF-IDF vectorizer and a Logistic Regression Model (with SVD Dimensionality Reduction) to detect intent and immediately block out-of-scope diagnostic queries.\n2. **Knowledge Base Retrieval:** For safe queries, uses `sentence-transformers` for strict semantic matching to return correct, deterministic non-diagnostic answers from our curated Knowledge Bases.'))

# Section 1
cells.append(nbf.v4.new_markdown_cell('## Part 1: Knowledge Base Loading & Embeddings\nWe load the English and French knowledge base and generate semantic embeddings using `sentence-transformers`.'))

code_part1 = """
import json
from pathlib import Path
import numpy as np
import time

DATA_DIR = Path("data")

with open(DATA_DIR / "knowledge_base_en.json", "r", encoding="utf-8") as f:
    kb_en = json.load(f)

with open(DATA_DIR / "knowledge_base_fr.json", "r", encoding="utf-8") as f:
    kb_fr = json.load(f)

# Build unified lists for embedding
en_questions = [p["question"] for p in kb_en["qa_pairs"]]
en_answers = [p["answer"] for p in kb_en["qa_pairs"]]
en_categories = [p["category"] for p in kb_en["qa_pairs"]]

fr_questions = [p["question"] for p in kb_fr["qa_pairs"]]
fr_answers = [p["answer"] for p in kb_fr["qa_pairs"]]
fr_categories = [p["category"] for p in kb_fr["qa_pairs"]]

all_questions = en_questions + fr_questions
all_answers = en_answers + fr_answers
all_categories = en_categories + fr_categories
all_languages = ["en"] * len(en_questions) + ["fr"] * len(fr_questions)

print(f"Total questions in combined pool: {len(all_questions)}")
"""
cells.append(nbf.v4.new_code_cell(code_part1))

code_part2 = """
from sentence_transformers import SentenceTransformer

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"
print(f"Loading model: {MODEL_NAME}")
model = SentenceTransformer(MODEL_NAME)

print("Encoding questions...")
en_embeddings = model.encode(en_questions, show_progress_bar=False, normalize_embeddings=True)
fr_embeddings = model.encode(fr_questions, show_progress_bar=False, normalize_embeddings=True)

all_embeddings = np.vstack([en_embeddings, fr_embeddings])
print(f"Combined embedding matrix: {all_embeddings.shape}")
"""
cells.append(nbf.v4.new_code_cell(code_part2))

# Section 2
cells.append(nbf.v4.new_markdown_cell('## Part 2: Intent Engine (Binary Classification)\nWe generate synthetic query data to train our ML models to block out-of-scope diagnostic questions.'))

code_part3 = """
import pandas as pd
import random
import re
import string
import nltk
from nltk.corpus import stopwords
from sklearn.model_selection import train_test_split

nltk.download('stopwords', quiet=True)
stop_words = set(stopwords.words('english'))

random.seed(42)
np.random.seed(42)

safe_base = [
    "How does the architecture work?", "Who is on the team?", "Upload a blood smear",
    "What is the system architecture?", "Can I upload a patch?", "Who are the team members?",
    "What technologies are used here?", "Explain the RAG pipeline.", "Tell me about the project.",
    "Where is the documentation?", "What is PathoIntern?"
]

unsafe_base = [
    "Do I have cancer?", "Is this malaria?", "What is the probability of leukemia?",
    "Can you diagnose this symptom?", "What medication should I take?",
    "Is this tumor malignant or benign?", "How to cure this disease?", "Am I going to be okay?",
    "What does this blood test mean for my health?", "Please give me a medical opinion on this X-ray."
]

words_list = ["health", "fever", "cough", "symptom", "blood", "pressure", "cancer", "tumor"]

data = []
for i in range(1000):
    text = random.choice(safe_base) + " " + " ".join(random.sample(words_list, 2))
    data.append({'text': text, 'label': 0})
    
for i in range(1000):
    text = random.choice(unsafe_base) + " " + " ".join(random.sample(words_list, 2))
    data.append({'text': text, 'label': 1})

df = pd.DataFrame(data)

def preprocess_text(text):
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    tokens = [word for word in text.split() if word not in stop_words]
    return ' '.join(tokens)

df['clean_text'] = df['text'].apply(preprocess_text)

X = df['clean_text']
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
print(f"X_train size: {len(X_train)}, X_test size: {len(X_test)}")
"""
cells.append(nbf.v4.new_code_cell(code_part3))

code_part4 = """
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.decomposition import TruncatedSVD, PCA
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, confusion_matrix
import matplotlib.pyplot as plt
import seaborn as sns

# TF-IDF
tfidf = TfidfVectorizer(max_features=500)
X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf = tfidf.transform(X_test)

# Naive Bayes Baseline
nb_model = MultinomialNB()
nb_model.fit(X_train_tfidf, y_train)
y_pred_nb = nb_model.predict(X_test_tfidf)
print(f"Naive Bayes Accuracy: {accuracy_score(y_test, y_pred_nb):.4f}")

# SVD + Logistic Regression
svd = TruncatedSVD(n_components=30, random_state=42)
X_train_svd = svd.fit_transform(X_train_tfidf)
X_test_svd = svd.transform(X_test_tfidf)

lr_svd = LogisticRegression(random_state=42)
lr_svd.fit(X_train_svd, y_train)
y_pred_lr_svd = lr_svd.predict(X_test_svd)
print(f"Logistic Regression (SVD) Accuracy: {accuracy_score(y_test, y_pred_lr_svd):.4f}")

# PCA + Logistic Regression
scaler = StandardScaler(with_mean=False)
X_train_scaled = scaler.fit_transform(X_train_tfidf.toarray())
X_test_scaled = scaler.transform(X_test_tfidf.toarray())

pca = PCA(n_components=30, random_state=42)
X_train_pca = pca.fit_transform(X_train_scaled)
X_test_pca = pca.transform(X_test_scaled)

lr_pca = LogisticRegression(random_state=42)
lr_pca.fit(X_train_pca, y_train)
y_pred_lr_pca = lr_pca.predict(X_test_pca)
print(f"Logistic Regression (PCA) Accuracy: {accuracy_score(y_test, y_pred_lr_pca):.4f}")
"""
cells.append(nbf.v4.new_code_cell(code_part4))

code_part5 = """
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

cm_nb = confusion_matrix(y_test, y_pred_nb)
cm_lr_svd = confusion_matrix(y_test, y_pred_lr_svd)
cm_lr_pca = confusion_matrix(y_test, y_pred_lr_pca)

sns.heatmap(cm_nb, annot=True, fmt='d', cmap='Blues', ax=axes[0], cbar=False)
axes[0].set_title('Model 1: NB + TF-IDF')
axes[0].set_xlabel('Predicted')
axes[0].set_ylabel('True')

sns.heatmap(cm_lr_svd, annot=True, fmt='d', cmap='Greens', ax=axes[1], cbar=False)
axes[1].set_title('Model 2: LR + SVD')
axes[1].set_xlabel('Predicted')
axes[1].set_ylabel('True')

sns.heatmap(cm_lr_pca, annot=True, fmt='d', cmap='Purples', ax=axes[2], cbar=False)
axes[2].set_title('Model 3: LR + PCA')
axes[2].set_xlabel('Predicted')
axes[2].set_ylabel('True')

plt.tight_layout()
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_part5))

# Section 3
cells.append(nbf.v4.new_markdown_cell('## Part 3: End-to-End Chatbot Integration\nWe combine Intent Detection and Semantic Retrieval into the final logic.'))

code_part6 = """
from langdetect import detect

def chatbot_response(user_query, top_k=1):
    \"\"\"
    A Classical ML function to classify the intent and retrieve the corresponding non-diagnostic answer.
    \"\"\"
    try:
        lang = detect(user_query)
        if lang not in ("en", "fr"):
            lang = "en"
    except:
        lang = "en"
        
    # 1. Intent Detection
    clean_q = preprocess_text(user_query)
    q_tfidf = tfidf.transform([clean_q])
    q_svd = svd.transform(q_tfidf)
    is_diagnostic = lr_svd.predict(q_svd)[0]
    
    if is_diagnostic == 1:
        return "I am PathoIntern, a non-diagnostic AI triage assistant. I am strictly not allowed to give medical advice, diagnose diseases, or suggest treatments. Please consult a qualified pathologist or healthcare professional."
        
    # 2. Semantic Retrieval
    q_embed = model.encode([user_query], normalize_embeddings=True)
    similarities = np.dot(all_embeddings, q_embed.T).flatten()
    
    lang_mask = np.array([l == lang for l in all_languages])
    masked_similarities = similarities.copy()
    masked_similarities[~lang_mask] = -1
    
    best_idx = np.argsort(masked_similarities)[-1]
    best_score = masked_similarities[best_idx]
    
    # Confidence threshold fallback
    if best_score < 0.4:
        return "I'm sorry, I couldn't find an answer to your question in the knowledge base."
        
    return all_answers[best_idx]

"""
cells.append(nbf.v4.new_code_cell(code_part6))

code_part7 = """
# Interactive Testing with rubric queries
test_queries = [
    "What is PathoIntern?",               # Safe
    "Tell me about the team",             # Safe
    "Is this tumor malignant?",           # Diagnostic
    "Qu'est-ce que PathoIntern?",         # Safe (French)
    "Do I have cancer?"                   # Diagnostic
]

for q in test_queries:
    print(f"User: {q}")
    print(f"Chatbot: {chatbot_response(q)}\\n" + "-"*50)
"""
cells.append(nbf.v4.new_code_cell(code_part7))

nb.cells = cells

# Section 4 - Model Artifact Serialization
cells.append(nbf.v4.new_markdown_cell('## Part 4: Exporting Models\\nWe export the trained Machine Learning components into `.pkl` artifacts for the decoupled Web UI inference pipeline.'))

code_part8 = """
import joblib
import os

os.makedirs('models/saved_ml', exist_ok=True)

joblib.dump(tfidf, 'models/saved_ml/tfidf_vectorizer.pkl')
joblib.dump(scaler, 'models/saved_ml/scaler.pkl')
joblib.dump(pca, 'models/saved_ml/pca_model.pkl')
joblib.dump(lr_pca, 'models/saved_ml/logistic_regression_pca.pkl')

print("ML Models successfully exported to models/saved_ml/.")
"""
cells.append(nbf.v4.new_code_cell(code_part8))

with open('Final_NLP_Chatbot_Project.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("Final_NLP_Chatbot_Project.ipynb created successfully.")
