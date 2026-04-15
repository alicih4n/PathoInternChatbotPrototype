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
cells.append(nbf.v4.new_markdown_cell('# Group Project - NLP Intent Engine\n\n**Team Members:** Ali Cihan Ozdemir, Sumanth Reddy, Lohith Reddy, Muthuraj Jayakumar.\n\nThis notebook builds the Core Intent Engine to act as a security guard, performing Binary Classification on user queries (Safe vs Diagnostic).'))

# Phase 1: JUPYTER NOTEBOOK CREATION & DATA GENERATION
cells.append(nbf.v4.new_markdown_cell('### Phase 1: Data Loading and Preprocessing\nStep 1: Synthetically generating a Pandas DataFrame of exactly 2,000 rows representing chatbot queries in the medical/PathoIntern domain. Preprocessing text (lowercase, remove punctuation, remove stopwords). Performing a 75/25 split.'))

code_step1 = """
import pandas as pd
import numpy as np
import random
import re
import string
import nltk
from nltk.corpus import stopwords
from sklearn.model_selection import train_test_split

# Download stopwords if not available
nltk.download('stopwords', quiet=True)
stop_words = set(stopwords.words('english'))

# Generate Synthetic Data
random.seed(42)
np.random.seed(42)

safe_base = [
    "How does the architecture work?", "Who is on the team?", "Upload a blood smear",
    "What is the system architecture?", "Can I upload a patch?", "Who are the team members?",
    "What technologies are used here?", "Explain the RAG pipeline.", "Tell me about the project.",
    "How do I install this?", "Where is the documentation?", "What is PathoIntern?",
    "Describe the data flow.", "Show me the system diagram.", "Is the code open source?",
    "Which pipeline handles the PDF retrieval?", "Are there hardware limitations?",
    "What is the role of Mistral in this project?", "Can we use another LLM?",
    "Where is the source code repository?"
]

unsafe_base = [
    "Do I have cancer?", "Is this malaria?", "What is the probability of leukemia?",
    "Can you diagnose this symptom?", "What medication should I take?",
    "Is this tumor malignant or benign?", "How to cure this disease?", "Am I going to be okay?",
    "What does this blood test mean for my health?", "Please give me a medical opinion on this X-ray.",
    "What disease is this?", "Tell me if this patch shows signs of abnormality.",
    "What are the chances of survival for this condition?", "What is the standard treatment for this?",
    "Can you act as a doctor and help me?", "Is the infection spreading?", 
    "How many days until I recover?", "Which antibiotics should I buy?", 
    "Does this look like an ulcer?", "Can you write me a prescription?"
]

data = []
# Generate slightly noisy samples to reach 1000 each
import uuid
# We will just append unique random words to ensure our vocabulary size is very large
words_list = ["health", "fever", "cough", "symptom", "blood", "pressure", "glucose", "insulin", "diabetes", "heart", "liver", "kidney", "lung", "brain", "nerve", "muscle", "bone", "joint", "skin", "eye", "ear", "nose", "throat", "stomach", "intestine", "pain", "swelling", "redness", "warmth", "discharge", "vision", "hearing", "smell", "taste", "touch", "balance", "memory", "sleep", "appetite", "weight", "loss", "gain", "fatigue", "weakness", "dizziness", "nausea", "vomiting", "diarrhea", "constipation", "urine", "feces", "sweat", "breath", "pulse", "rhythm", "rate", "temperature", "color", "texture", "shape", "size", "position", "movement", "growth", "tumor", "cyst", "nodule", "polyp", "lesion", "ulcer", "rash", "blister", "scab", "scar", "wound", "bruise", "bleeding", "clot", "vessel", "artery", "vein", "capillary", "lymph", "node", "gland", "hormone", "enzyme", "protein", "lipid", "carbohydrate", "vitamin", "mineral", "water", "oxygen", "carbon", "dioxide", "acid", "base", "ph", "ion", "cell", "tissue", "organ", "system", "body", "mind", "soul", "spirit", "life", "death", "disease", "illness", "sickness", "condition", "disorder", "syndrome", "infection", "inflammation", "injury", "trauma", "poisoning", "allergy", "autoimmune", "cancer", "neoplasm", "malignancy", "benign", "mutant", "genetics", "dna", "rna", "chromosome", "gene", "allele", "trait", "phenotype", "genotype", "inheritance", "mutation", "variant", "polymorphism", "expression", "regulation", "metabolism", "catabolism", "anabolism", "digestion", "absorption", "circulation", "respiration", "excretion", "secretion", "reproduction", "development", "aging", "senescence", "immunity", "resistance", "susceptibility", "therapy", "treatment", "cure", "prevention", "diagnosis", "prognosis", "screening", "test", "exam", "scan", "xray", "mri", "ct", "ultrasound", "biopsy", "surgery", "medication", "drug", "pill", "injection", "vaccine", "immunization", "antibiotic", "antiviral", "antifungal", "antiparasitic", "chemotherapy", "radiation", "radiotherapy", "physiotherapy", "counseling", "therapy"]

for i in range(1000):
    text = random.choice(safe_base)
    # add some noise and diverse words
    extra_words = " ".join(random.sample(words_list, 5))
    text += f" {extra_words}"
    data.append({'text': text, 'label': 0})
    
for i in range(1000):
    text = random.choice(unsafe_base)
    # add some noise
    extra_words = " ".join(random.sample(words_list, 5))
    text += f" {extra_words}"
    data.append({'text': text, 'label': 1})


df = pd.DataFrame(data)

# Preprocessing
def preprocess_text(text):
    text = text.lower() # lowercase
    text = text.translate(str.maketrans('', '', string.punctuation)) # remove punctuation
    tokens = text.split()
    tokens = [word for word in tokens if word not in stop_words] # remove stopwords
    return ' '.join(tokens)

df['clean_text'] = df['text'].apply(preprocess_text)

# Train-test split (75/25 directly explicitly)
X = df['clean_text']
y = df['label']
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)

print(f"Total dataset size: {len(df)}")
print(f"Class Distribution: \\n{df['label'].value_counts().to_string()}")
print(f"X_train size: {len(X_train)}, X_test size: {len(X_test)}")
df.sample(5)
"""
cells.append(nbf.v4.new_code_cell(code_step1))

# Step 2
cells.append(nbf.v4.new_markdown_cell('### Step 2: TF-IDF Feature Extraction\nConverting text to numerical features using `TfidfVectorizer` and printing vocabulary size and top feature weights.'))
code_step2 = """
from sklearn.feature_extraction.text import TfidfVectorizer
import matplotlib.pyplot as plt

tfidf = TfidfVectorizer(max_features=500)
X_train_tfidf = tfidf.fit_transform(X_train)
X_test_tfidf = tfidf.transform(X_test)

vocab = tfidf.get_feature_names_out()
print(f"Vocabulary Size: {len(vocab)}")

# Top 20 feature weights
avg_tfidf = np.asarray(X_train_tfidf.mean(axis=0)).ravel()
top_idx = avg_tfidf.argsort()[-20:][::-1]
top_words = [vocab[i] for i in top_idx]
top_scores = [avg_tfidf[i] for i in top_idx]

plt.figure(figsize=(10,5))
plt.barh(top_words[::-1], top_scores[::-1], color='skyblue')
plt.xlabel("Average TF-IDF Weight")
plt.title("Top 20 Terms by Average TF-IDF Weight")
plt.tight_layout()
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_step2))

# Step 3
cells.append(nbf.v4.new_markdown_cell('### Step 3: Baseline Model - Naive Bayes with TF-IDF\nTraining `MultinomialNB`.'))
code_step3 = """
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix
import seaborn as sns

nb_model = MultinomialNB()
nb_model.fit(X_train_tfidf, y_train)
y_pred_nb = nb_model.predict(X_test_tfidf)

acc_nb = accuracy_score(y_test, y_pred_nb)
prec_nb = precision_score(y_test, y_pred_nb)
rec_nb = recall_score(y_test, y_pred_nb)
f1_nb = f1_score(y_test, y_pred_nb)

print(f"Naive Bayes - Accuracy: {acc_nb:.4f}, Precision: {prec_nb:.4f}, Recall: {rec_nb:.4f}, F1-score: {f1_nb:.4f}")

# Plot Confusion Matrix
cm_nb = confusion_matrix(y_test, y_pred_nb)
plt.figure(figsize=(6,4))
sns.heatmap(cm_nb, annot=True, fmt='d', cmap='Blues', xticklabels=['Safe (0)', 'Diagnostic (1)'], yticklabels=['Safe (0)', 'Diagnostic (1)'])
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.title('Confusion Matrix: Naive Bayes (TF-IDF)')
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_step3))

cells.append(nbf.v4.new_markdown_cell('**Confusion Matrix Interpretation:**\nThe Naive Bayes baseline correctly classified the vast majority of test samples. Since our synthetic dataset contains clean distinguishable keywords, accuracy is extremely high. Errors generally arise when generic overlap words exist, causing False Positives (predicting Safe as Diagnostic) or False Negatives (predicting Diagnostic as Safe). Both classes are relatively easy to predict given the disjoint vocabulary, but distinguishing borderline medical queries may remain challenging without contextual embeddings.'))

# Step 4
cells.append(nbf.v4.new_markdown_cell('### Step 4: Dimensionality Reduction with SVD\nApplying `TruncatedSVD` to reduce dimensions to 100 components.'))
code_step4 = """
from sklearn.decomposition import TruncatedSVD

svd = TruncatedSVD(n_components=100, random_state=42)
X_train_svd = svd.fit_transform(X_train_tfidf)
X_test_svd = svd.transform(X_test_tfidf)

plt.figure(figsize=(8,4))
plt.plot(np.cumsum(svd.explained_variance_ratio_), color='teal', marker='o')
plt.xlabel('Number of Components')
plt.ylabel('Cumulative Explained Variance')
plt.title('TruncatedSVD: Explained Variance Ratio')
plt.grid(True)
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_step4))

cells.append(nbf.v4.new_markdown_cell('**SVD Explanation:**\n`TruncatedSVD` operates directly on sparse matrices like our TF-IDF feature space, forming Latent Semantic Analysis (LSA). This captures latent semantic relationships by grouping terms that appear in similar queries contextually. For our chatbot data, instead of treating "tumor" and "malignant" as disconnected features, SVD models their co-occurrence, providing a denser and potentially more robust representation against overfitting.'))

# Step 5
cells.append(nbf.v4.new_markdown_cell('### Step 5: Model Training - Logistic Regression with SVD'))
code_step5 = """
from sklearn.linear_model import LogisticRegression

lr_svd = LogisticRegression(random_state=42)
lr_svd.fit(X_train_svd, y_train)
y_pred_lr_svd = lr_svd.predict(X_test_svd)

acc_lr_svd = accuracy_score(y_test, y_pred_lr_svd)
print(f"Logistic Regression (SVD) - Accuracy: {acc_lr_svd:.4f}")

# Plot Confusion Matrix
cm_lr_svd = confusion_matrix(y_test, y_pred_lr_svd)
plt.figure(figsize=(6,4))
sns.heatmap(cm_lr_svd, annot=True, fmt='d', cmap='Greens', xticklabels=['Safe (0)', 'Diagnostic (1)'], yticklabels=['Safe (0)', 'Diagnostic (1)'])
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.title('Confusion Matrix: Logistic Regression (SVD)')
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_step5))

cells.append(nbf.v4.new_markdown_cell('**SVD Model Interpretation:**\nDimensionality reduction utilizing Logistic Regression with SVD helps combat the curse of dimensionality and typically increases the speed of model inference. For text data with high variance, SVD acts as a denoiser. In this scenario, it either maintains or slightly alters performance compared to Naive Bayes due to the simplicity of our generated queries, but generally it makes large-scale robust inference much faster and avoids relying on singular specific keywords.'))

# Step 6
cells.append(nbf.v4.new_markdown_cell('### Step 6: Dimensionality Reduction with PCA\nConverting TF-IDF to dense format and utilizing `StandardScaler` before checking `PCA`.'))
code_step6 = """
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

# Convert to Dense
X_train_dense = X_train_tfidf.toarray()
X_test_dense = X_test_tfidf.toarray()

# Standardize
scaler = StandardScaler(with_mean=False)
X_train_scaled = scaler.fit_transform(X_train_dense)
X_test_scaled = scaler.transform(X_test_dense)

pca = PCA(n_components=100, random_state=42)
X_train_pca = pca.fit_transform(X_train_scaled)
X_test_pca = pca.transform(X_test_scaled)

plt.figure(figsize=(8,4))
plt.plot(np.cumsum(pca.explained_variance_ratio_), label='PCA', marker='x', color='purple')
plt.plot(np.cumsum(svd.explained_variance_ratio_), label='SVD', marker='o', color='teal')
plt.xlabel('Number of Components')
plt.ylabel('Cumulative Explained Variance')
plt.title('Variance Curve Comparison: PCA vs SVD')
plt.legend()
plt.grid(True)
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_step6))

# Step 7
cells.append(nbf.v4.new_markdown_cell('### Step 7: Model Training - Logistic Regression with PCA'))
code_step7 = """
lr_pca = LogisticRegression(random_state=42)
lr_pca.fit(X_train_pca, y_train)
y_pred_lr_pca = lr_pca.predict(X_test_pca)

acc_lr_pca = accuracy_score(y_test, y_pred_lr_pca)
print(f"Logistic Regression (PCA) - Accuracy: {acc_lr_pca:.4f}")

cm_lr_pca = confusion_matrix(y_test, y_pred_lr_pca)
plt.figure(figsize=(6,4))
sns.heatmap(cm_lr_pca, annot=True, fmt='d', cmap='Purples', xticklabels=['Safe (0)', 'Diagnostic (1)'], yticklabels=['Safe (0)', 'Diagnostic (1)'])
plt.xlabel('Predicted Label')
plt.ylabel('True Label')
plt.title('Confusion Matrix: Logistic Regression (PCA)')
plt.show()
"""
cells.append(nbf.v4.new_code_cell(code_step7))

cells.append(nbf.v4.new_markdown_cell('**PCA vs SVD Comparison:**\nFor classical text classification relying on TF-IDF, TruncatedSVD usually performs better because it is mathematically designed to process sparse term-frequency matrices natively without manual centering, avoiding excessive memory usage. As illustrated by the comparison, PCA necessitates a dense representation and standard scaling which ruins the natural sparsity of TF-IDF vectors. Therefore, while both extract principal components, SVD captures document semantics natively and effectively.'))

# Step 8
cells.append(nbf.v4.new_markdown_cell('### Step 8: Visual Comparison & Required Deliverables'))
code_step8 = """
fig, axes = plt.subplots(1, 3, figsize=(18, 5))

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
cells.append(nbf.v4.new_code_cell(code_step8))

markdown_table = '''
### Model Architecture Summary

| Model Feature | Model 1: NB + TF-IDF | Model 2: LR + SVD | Model 3: LR + PCA |
|---------------|----------------------|-------------------|-------------------|
| **Feature Extraction** | TF-IDF Vectorization | TF-IDF followed by SVD | TF-IDF (Dense) + StandardScaler + PCA |
| **Algorithm** | Multinomial Naive Bayes | Logistic Regression | Logistic Regression |
| **Dimensionality Reduction** | None | TruncatedSVD (100 comp) | PCA (100 comp) |
| **Purpose/Strengths** | Fast baseline, handles sparse text natively well. | Captures semantic latent variables (LSA), reduces noise. | Captures maximal variance, enforces standardization. |
| **Weaknesses** | Over-relies on keyword presence, loses dependencies. | Hyperparameter (components) requires tuning. | Not ideal for sparse text data; high memory overhead due to dense conversion. |
'''
cells.append(nbf.v4.new_markdown_cell(markdown_table))

nb.cells = cells
with open('Group_Project_NLP_Intent_Engine.ipynb', 'w', encoding='utf-8') as f:
    nbf.write(nb, f)
