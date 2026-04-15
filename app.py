from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import uvicorn
import joblib
import numpy as np
import json
import string
import os
from pathlib import Path
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer
from langdetect import detect
import nltk
from nltk.corpus import stopwords

# Ensure stopwords are available
nltk.download('stopwords', quiet=True)
stop_words = set(stopwords.words('english'))

app = FastAPI(title="PathoIntern ML Chatbot REST API")

# --- Globals for ML Artifacts ---
tfidf = None
scaler = None
pca = None
lr_pca = None
retriever = None
all_embeddings = None
all_answers = []
all_languages = []

def preprocess_text(text):
    text = text.lower()
    text = text.translate(str.maketrans('', '', string.punctuation))
    tokens = [word for word in text.split() if word not in stop_words]
    return ' '.join(tokens)

@app.on_event("startup")
async def load_models():
    global tfidf, scaler, pca, lr_pca, retriever, all_embeddings, all_answers, all_languages
    
    print("Loading Classical ML Models...")
    # Load ML artifacts
    base_path = Path('models/saved_ml')
    tfidf = joblib.load(base_path / 'tfidf_vectorizer.pkl')
    scaler = joblib.load(base_path / 'scaler.pkl')
    pca = joblib.load(base_path / 'pca_model.pkl')
    lr_pca = joblib.load(base_path / 'logistic_regression_pca.pkl')
    
    # Load Retrieval Model
    print("Loading SentenceTransformer...")
    retriever = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")
    
    # Load JSON Knowledge Bases
    print("Loading Knowledge Bases...")
    DATA_DIR = Path("data")
    with open(DATA_DIR / "knowledge_base_en.json", "r", encoding="utf-8") as f:
        kb_en = json.load(f)
    with open(DATA_DIR / "knowledge_base_fr.json", "r", encoding="utf-8") as f:
        kb_fr = json.load(f)
        
    en_questions = [p["question"] for p in kb_en["qa_pairs"]]
    en_answers = [p["answer"] for p in kb_en["qa_pairs"]]
    
    fr_questions = [p["question"] for p in kb_fr["qa_pairs"]]
    fr_answers = [p["answer"] for p in kb_fr["qa_pairs"]]
    
    all_questions = en_questions + fr_questions
    all_answers = en_answers + fr_answers
    all_languages = ["en"] * len(en_questions) + ["fr"] * len(fr_questions)
    
    print("Generating Knowledge Base Embeddings...")
    en_embeds = retriever.encode(en_questions, show_progress_bar=False, normalize_embeddings=True)
    fr_embeds = retriever.encode(fr_questions, show_progress_bar=False, normalize_embeddings=True)
    
    all_embeddings = np.vstack([en_embeds, fr_embeds])
    print("System fully operational.")

class ChatRequest(BaseModel):
    query: str

class ChatResponse(BaseModel):
    answer: str
    intent_badge: str
    confidence: float

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(req: ChatRequest):
    user_query = req.query
    
    try:
        lang = detect(user_query)
        if lang not in ("en", "fr"): lang = "en"
    except:
        lang = "en"
        
    # Phase 1: Intent Detection (Safe vs Diagnostic)
    clean_q = preprocess_text(user_query)
    q_tfidf = tfidf.transform([clean_q])
    q_scaled = scaler.transform(q_tfidf.toarray())
    q_pca = pca.transform(q_scaled)
    is_diagnostic = lr_pca.predict(q_pca)[0]
    
    if is_diagnostic == 1:
        return ChatResponse(
            answer="I am PathoIntern, a non-diagnostic AI triage assistant. I am strictly not allowed to give medical advice, diagnose diseases, or suggest treatments. Please consult a qualified pathologist or healthcare professional.",
            intent_badge="Diagnostic (Blocked)",
            confidence=1.0
        )
        
    # Phase 2: Semantic Retrieval for Safe Queries
    q_embed = retriever.encode([user_query], normalize_embeddings=True)
    similarities = np.dot(all_embeddings, q_embed.T).flatten()
    
    lang_mask = np.array([l == lang for l in all_languages])
    masked_similarities = similarities.copy()
    masked_similarities[~lang_mask] = -1
    
    best_idx = np.argsort(masked_similarities)[-1]
    best_score = float(masked_similarities[best_idx])
    
    if best_score < 0.4:
        return ChatResponse(
            answer="I'm sorry, I couldn't find an answer to your question in the knowledge base.",
            intent_badge="Out of Scope",
            confidence=best_score
        )
        
    return ChatResponse(
        answer=all_answers[best_idx],
        intent_badge="Safe (Project Query)",
        confidence=best_score
    )

@app.get("/", response_class=HTMLResponse)
async def get_ui():
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>PathoIntern Classical ML Chatbot</title>
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
        <style>
            :root {
                --bg: #0f172a;
                --surface: rgba(30, 41, 59, 0.7);
                --surface-border: rgba(255, 255, 255, 0.1);
                --text-main: #f8fafc;
                --text-muted: #94a3b8;
                --accent: #3b82f6;
                --accent-hover: #2563eb;
                --safe-badge: rgba(16, 185, 129, 0.2);
                --safe-text: #34d399;
                --diag-badge: rgba(239, 68, 68, 0.2);
                --diag-text: #f87171;
            }
            * { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Inter', sans-serif; }
            body { 
                background: radial-gradient(circle at top right, #1e1b4b, var(--bg));
                color: var(--text-main); height: 100vh; display: flex; 
                flex-direction: column; align-items: center; padding: 2rem;
            }
            .chat-container {
                width: 100%; max-width: 800px; height: 85vh;
                background: var(--surface); backdrop-filter: blur(12px);
                border: 1px solid var(--surface-border); border-radius: 16px;
                display: flex; flex-direction: column; overflow: hidden;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
            }
            .header {
                padding: 1.5rem; text-align: center; border-bottom: 1px solid var(--surface-border);
                background: rgba(15, 23, 42, 0.5);
            }
            .header h1 { font-size: 1.25rem; font-weight: 600; letter-spacing: 0.5px; }
            .header p { font-size: 0.85rem; color: var(--text-muted); margin-top: 5px; }
            .messages {
                flex: 1; padding: 1.5rem; overflow-y: auto; display: flex; flex-direction: column; gap: 1rem;
            }
            .message { max-width: 80%; padding: 1rem 1.2rem; border-radius: 12px; line-height: 1.5; font-size: 0.95rem; position: relative; }
            .user-msg { background: var(--accent); color: white; align-self: flex-end; border-bottom-right-radius: 2px;}
            .bot-msg { background: rgba(255, 255, 255, 0.05); border: 1px solid var(--surface-border); align-self: flex-start; border-bottom-left-radius: 2px;}
            
            .badge {
                display: inline-block; padding: 0.25rem 0.6rem; border-radius: 999px;
                font-size: 0.7rem; font-weight: 600; letter-spacing: 0.5px; margin-top: 0.5rem;
                text-transform: uppercase;
            }
            .badge.safe { background: var(--safe-badge); color: var(--safe-text); }
            .badge.diagnostic { background: var(--diag-badge); color: var(--diag-text); }
            
            .input-area {
                padding: 1rem; border-top: 1px solid var(--surface-border);
                display: flex; gap: 0.5rem; background: rgba(15, 23, 42, 0.5);
            }
            input {
                flex: 1; padding: 1rem 1.2rem; border-radius: 999px; border: 1px solid var(--surface-border);
                background: rgba(0, 0, 0, 0.2); color: white; outline: none; font-size: 0.95rem;
                transition: border-color 0.2s;
            }
            input:focus { border-color: var(--accent); }
            button {
                padding: 0 1.5rem; border-radius: 999px; border: none; background: var(--accent);
                color: white; font-weight: 600; cursor: pointer; transition: background 0.2s;
            }
            button:hover { background: var(--accent-hover); }
        </style>
    </head>
    <body>
        <div class="chat-container">
            <div class="header">
                <h1>PathoIntern Classical ML Chatbot</h1>
                <p>Pure Deterministic Retrieval • Zero LLMs • Safe Triage System</p>
            </div>
            <div class="messages" id="chat">
                <div class="message bot-msg">Hello! I am the PathoIntern Retrieval-Based assistant. Ask me about the project architecture, RAG pipelines, or the team. Please note that I am completely incapable of diagnosing health conditions.</div>
            </div>
            <div class="input-area">
                <input type="text" id="userInput" placeholder="Ask about PathoIntern..." autocomplete="off">
                <button onclick="sendMessage()">Send</button>
            </div>
        </div>
        
        <script>
            const chat = document.getElementById('chat');
            const input = document.getElementById('userInput');
            
            input.addEventListener("keypress", function(event) {
                if (event.key === "Enter") {
                    event.preventDefault();
                    sendMessage();
                }
            });

            async function sendMessage() {
                const text = input.value.trim();
                if (!text) return;
                
                input.value = '';
                addMessage(text, 'user-msg');
                
                const loadingDiv = addMessage('...', 'bot-msg', true);
                chat.scrollTop = chat.scrollHeight;
                
                try {
                    const res = await fetch('/chat', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ query: text })
                    });
                    
                    const data = await res.json();
                    
                    chat.removeChild(loadingDiv);
                    
                    let badgeClass = data.intent_badge.includes('Diagnostic') ? 'diagnostic' : 'safe';
                    if (data.intent_badge === 'Out of Scope') badgeClass = 'diagnostic';
                    
                    const htmlResponse = data.answer + `<br><span class="badge ${badgeClass}">${data.intent_badge}</span>`;
                    addMessage(htmlResponse, 'bot-msg', false, true);
                    
                } catch (e) {
                    chat.removeChild(loadingDiv);
                    addMessage("Error communicating with server.", 'bot-msg');
                }
                chat.scrollTop = chat.scrollHeight;
            }
            
            function addMessage(text, className, isLoading=false, isHtml=false) {
                const div = document.createElement('div');
                div.className = `message ${className}`;
                if(isHtml) {
                    div.innerHTML = text;
                } else {
                    div.innerText = text;
                }
                chat.appendChild(div);
                return div;
            }
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=7860)
