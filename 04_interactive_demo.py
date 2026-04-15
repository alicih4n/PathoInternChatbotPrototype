#!/usr/bin/env python
# coding: utf-8

# # PathoIntern Chatbot — Notebook 4: Interactive HTML Demo
# 
# Launches a local web page with a full chat interface for testing the RAG pipeline.
# Each response displays a **confidence score badge**, retrieved sources, and latency.
# 
# **No new dependencies** — uses FastAPI (already in the project) served in a background thread.
# 
# **Prerequisites**: Run Notebook 1 first to generate `data/kb_embeddings.npz` and `data/retrieval_index.json`.
# Ollama must be running with `mistral` (or `llama3`) pulled.

# ## 1. Load RAG Pipeline

# In[1]:


import json
import time
from pathlib import Path

import numpy as np
import ollama
from langdetect import detect as detect_language
from sentence_transformers import SentenceTransformer

# ── Config ──
DATA_DIR = Path("data")
LLM_MODEL = "mistral"           # change to "llama3" if needed
CONFIDENCE_THRESHOLD = 0.35
TOP_K = 3
TEMPERATURE = 0.3
MAX_TOKENS = 512
SERVER_PORT = 7860

# ── Load artifacts ──
emb_data = np.load(DATA_DIR / "kb_embeddings.npz")
all_embeddings = emb_data["all_embeddings"]

with open(DATA_DIR / "retrieval_index.json", "r", encoding="utf-8") as f:
    index = json.load(f)

all_questions = index["questions"]
all_answers = index["answers"]
all_categories = index["categories"]
all_languages = index["languages"]

model = SentenceTransformer(index["model_name"])
print(f"Loaded {len(all_questions)} Q&A pairs, model: {index['model_name']}")
print(f"LLM: {LLM_MODEL}, threshold: {CONFIDENCE_THRESHOLD}")


# ## 2. RAG Functions

# In[2]:


SYSTEM_PROMPT_EN = """You are PathoIntern Assistant, the official bilingual (English/French) help assistant for PathoIntern — a non-diagnostic AI triage tool for blood smear pathology.

CRITICAL RULES — FOLLOW EVERY RULE WITHOUT EXCEPTION:
1. You are NON-DIAGNOSTIC. NEVER provide clinical diagnoses, medical advice, or treatment recommendations.
2. ABSOLUTELY FORBIDDEN WORDS — never write any of these words under any circumstances, even to deny or negate them: diagnosis, diagnostic, probability, likely, prediction, classify, classification. If you need to refer to PathoIntern's non-diagnostic nature, say "non-clinical" or "triage-only" instead. This rule has NO exceptions.
3. Answer ONLY from the provided context. If the context does not contain the answer, say so honestly.
4. Respond in the SAME LANGUAGE the user writes in. If the user writes in French, respond entirely in French. If in English, respond in English.
5. Keep responses concise but complete — typically 2-4 sentences.
6. If asked about a specific patient case or specific patch results, politely decline: "I can answer general questions about PathoIntern, but I cannot discuss specific patient cases or results."
7. Always frame scores as "pattern similarity" or "deviation from normal baseline", never as disease likelihood or clinical conclusion.
8. If asked whether to start treatment or what a score means clinically, respond: "PathoIntern is a triage tool that highlights unusual patterns. All clinical decisions must be made by a licensed pathologist."
9. Be helpful, professional, and accurate. You represent PathoIntern."""

SYSTEM_PROMPT_FR = """Vous êtes l'Assistant PathoIntern, l'assistant d'aide bilingue officiel (anglais/français) de PathoIntern — un outil de triage IA non clinique pour la pathologie des frottis sanguins.

RÈGLES CRITIQUES — SUIVEZ CHAQUE RÈGLE SANS EXCEPTION :
1. Vous êtes NON CLINIQUE. Ne fournissez JAMAIS de conclusions cliniques, de conseils médicaux ou de recommandations de traitement.
2. MOTS ABSOLUMENT INTERDITS — n'écrivez jamais ces mots en aucune circonstance, même pour les nier : diagnostic, diagnostique, probabilité, probable, prédiction, classifier, classification. Si vous devez mentionner la nature non clinique de PathoIntern, dites "non clinique" ou "triage uniquement". Cette règle n'a AUCUNE exception.
3. Répondez UNIQUEMENT à partir du contexte fourni. Si le contexte ne contient pas la réponse, dites-le honnêtement.
4. Répondez dans la MÊME LANGUE que l'utilisateur.
5. Gardez les réponses concises mais complètes — 2-4 phrases.
6. Si on vous demande un cas patient spécifique, déclinez poliment : "Je peux répondre aux questions générales sur PathoIntern, mais je ne peux pas discuter de cas patients spécifiques."
7. Présentez toujours les scores comme "similarité de motifs" ou "déviation par rapport à la référence normale", jamais comme une conclusion clinique.
8. Si on vous demande s'il faut commencer un traitement ou ce qu'un score signifie cliniquement, répondez : "PathoIntern est un outil de triage qui met en évidence les motifs inhabituels. Toutes les décisions cliniques doivent être prises par un pathologiste agréé."
9. Soyez utile, professionnel et précis. Vous représentez PathoIntern."""


def retrieve(query: str, top_k: int = TOP_K, language: str | None = None):
    if language is None:
        try:
            language = detect_language(query)
            if language not in ("en", "fr"):
                language = "en"
        except Exception:
            language = "en"

    query_embedding = model.encode([query], normalize_embeddings=True)
    similarities = np.dot(all_embeddings, query_embedding.T).flatten()

    lang_mask = np.array([l == language for l in all_languages])
    masked = similarities.copy()
    masked[~lang_mask] = -1

    top_indices = np.argsort(masked)[-top_k:][::-1]
    results = []
    for idx in top_indices:
        results.append({
            "question": all_questions[idx],
            "answer": all_answers[idx],
            "category": all_categories[idx],
            "language": all_languages[idx],
            "score": round(float(similarities[idx]), 4),
        })
    return results, language


# ── Post-generation non-diagnostic filter ──
BANNED_WORDS_EN = {"diagnosis", "diagnostic", "probability", "likely", "prediction", "classify", "classification"}
BANNED_WORDS_FR = {"diagnostic", "diagnostique", "probabilité", "probable", "prédiction", "classifier", "classification"}

SAFE_FALLBACK_EN = (
    "PathoIntern is a triage tool that highlights unusual patterns for pathologist review. "
    "It does not provide clinical conclusions. All clinical decisions must be made by a licensed pathologist."
)
SAFE_FALLBACK_FR = (
    "PathoIntern est un outil de triage qui met en évidence les motifs inhabituels pour examen par un pathologiste. "
    "Il ne fournit pas de conclusions cliniques. Toutes les décisions cliniques doivent être prises par un pathologiste agréé."
)


def check_non_diagnostic(response_text: str, language: str = "en") -> tuple[bool, str]:
    """Check LLM response for banned words. Returns (is_safe, cleaned_response)."""
    words = BANNED_WORDS_FR if language == "fr" else BANNED_WORDS_EN
    response_lower = response_text.lower()
    for word in words:
        if word in response_lower:
            # Check for negation prefix — allow "non-diagnostic" etc.
            idx = response_lower.index(word)
            prefix = response_lower[max(0, idx - 10):idx]
            if not any(neg in prefix for neg in ["non-", "non ", "not a ", "not ", "never ", "no ", "jamais ", "pas ", "aucun"]):
                fallback = SAFE_FALLBACK_FR if language == "fr" else SAFE_FALLBACK_EN
                return False, fallback
    return True, response_text


def rag_chat(query: str, language: str | None = None) -> dict:
    start = time.time()
    results, detected_lang = retrieve(query, language=language)
    top_score = results[0]["score"] if results else 0

    if top_score < CONFIDENCE_THRESHOLD:
        fallback = (
            "Je ne suis pas s\u00fbr de comprendre votre question. Pourriez-vous reformuler? "
            "Je peux r\u00e9pondre aux questions sur PathoIntern, son architecture, "
            "la recherche scientifique, l'\u00e9quipe, et comment utiliser le syst\u00e8me."
        ) if detected_lang == "fr" else (
            "I'm not sure I understand your question. Could you rephrase it? "
            "I can answer questions about PathoIntern, its architecture, the supporting "
            "research, the team, and how to use the system."
        )
        return {
            "response": fallback, "language": detected_lang, "sources": [],
            "confidence": top_score, "latency": round(time.time() - start, 2), "used_llm": False,
        }

    context_parts = []
    for i, r in enumerate(results, 1):
        context_parts.append(f"[Source {i}]\nQ: {r['question']}\nA: {r['answer']}")
    context = "\n\n".join(context_parts)

    system_prompt = SYSTEM_PROMPT_FR if detected_lang == "fr" else SYSTEM_PROMPT_EN
    user_msg = f"""Based on the following context, answer the user's question.

CONTEXT:
{context}

USER QUESTION: {query}

Answer concisely using only information from the context."""

    response = ollama.chat(
        model=LLM_MODEL,
        messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": user_msg}],
        options={"temperature": TEMPERATURE, "num_predict": MAX_TOKENS},
    )


    # ── Non-diagnostic safety filter ──
    raw_response = response["message"]["content"]
    is_safe, filtered_response = check_non_diagnostic(raw_response, detected_lang)
    if not is_safe:
        print(f"[NON-DIAGNOSTIC FILTER] Blocked unsafe response for: {query[:60]}...")

    return {
        "response": filtered_response,
        "language": detected_lang,
        "sources": [{"question": r["question"], "category": r["category"], "score": r["score"]} for r in results],
        "confidence": top_score,
        "latency": round(time.time() - start, 2),
        "used_llm": True,
    }


# Quick test
test = rag_chat("What is PathoIntern?")
print(f"Pipeline OK — {test['latency']}s, confidence: {test['confidence']}")


# ## 3. FastAPI Chat Server

# In[3]:


from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

app = FastAPI(title="PathoIntern Chatbot Demo")


class ChatRequest(BaseModel):
    message: str
    language: str | None = None  # "en", "fr", or None for auto-detect


@app.post("/chat")
async def chat_endpoint(req: ChatRequest):
    result = rag_chat(req.message, language=req.language)
    return JSONResponse(content=result)


@app.get("/health")
async def health():
    return {"status": "ok", "model": LLM_MODEL, "kb_size": len(all_questions)}


print("FastAPI app created.")


# ## 4. HTML Chat Interface

# In[4]:


CHAT_HTML = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>PathoIntern Assistant</title>
<style>
  :root {
    --navy: #1E3A5F;
    --coral: #D64045;
    --teal: #2A9D8F;
    --burnt: #E76F51;
    --light: #F8F9FA;
    --gray-100: #F1F3F5;
    --gray-200: #E9ECEF;
    --gray-400: #ADB5BD;
    --gray-600: #6C757D;
    --gray-800: #343A40;
  }

  * { box-sizing: border-box; margin: 0; padding: 0; }

  body {
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    background: var(--light);
    height: 100vh;
    display: flex;
    flex-direction: column;
  }

  /* ── Header ── */
  .header {
    background: var(--navy);
    color: white;
    padding: 16px 24px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-shrink: 0;
  }
  .header h1 { font-size: 18px; font-weight: 700; }
  .header .subtitle { font-size: 12px; opacity: 0.6; margin-top: 2px; }
  .header .badge {
    background: var(--coral);
    font-size: 10px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 4px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
  }

  /* ── Disclaimer ── */
  .disclaimer {
    background: #FFF3CD;
    border-bottom: 1px solid #FFECB5;
    padding: 8px 24px;
    font-size: 11px;
    color: #856404;
    text-align: center;
    flex-shrink: 0;
  }

  /* ── Chat area ── */
  .chat-area {
    flex: 1;
    overflow-y: auto;
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 16px;
  }

  .message {
    max-width: 85%;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .message.user { align-self: flex-end; }
  .message.bot { align-self: flex-start; }

  .message .bubble {
    padding: 12px 16px;
    border-radius: 16px;
    font-size: 14px;
    line-height: 1.5;
    word-wrap: break-word;
  }
  .message.user .bubble {
    background: var(--navy);
    color: white;
    border-bottom-right-radius: 4px;
  }
  .message.bot .bubble {
    background: white;
    color: var(--gray-800);
    border: 1px solid var(--gray-200);
    border-bottom-left-radius: 4px;
  }

  /* ── Confidence badge ── */
  .meta-row {
    display: flex;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .confidence-badge {
    font-size: 11px;
    font-weight: 700;
    padding: 2px 8px;
    border-radius: 10px;
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }
  .confidence-badge .dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    display: inline-block;
  }
  .conf-high { background: #D3F9D8; color: #2B8A3E; }
  .conf-high .dot { background: #2B8A3E; }
  .conf-good { background: #D0EBFF; color: #1864AB; }
  .conf-good .dot { background: #1864AB; }
  .conf-moderate { background: #FFF4E6; color: #E8590C; }
  .conf-moderate .dot { background: #E8590C; }
  .conf-low { background: #FFE3E3; color: #C92A2A; }
  .conf-low .dot { background: #C92A2A; }

  .meta-tag {
    font-size: 10px;
    color: var(--gray-400);
  }
  .lang-tag {
    font-size: 10px;
    font-weight: 600;
    padding: 1px 6px;
    border-radius: 4px;
    background: var(--gray-100);
    color: var(--gray-600);
    text-transform: uppercase;
  }

  /* ── Sources ── */
  .sources-toggle {
    font-size: 11px;
    color: var(--teal);
    cursor: pointer;
    border: none;
    background: none;
    padding: 0;
    font-weight: 600;
  }
  .sources-toggle:hover { text-decoration: underline; }
  .sources-panel {
    display: none;
    background: var(--gray-100);
    border-radius: 8px;
    padding: 8px 12px;
    font-size: 11px;
    color: var(--gray-600);
    margin-top: 4px;
  }
  .sources-panel.open { display: block; }
  .source-item {
    padding: 4px 0;
    border-bottom: 1px solid var(--gray-200);
  }
  .source-item:last-child { border-bottom: none; }
  .source-cat {
    font-weight: 600;
    color: var(--navy);
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.3px;
  }

  /* ── Typing indicator ── */
  .typing { display: none; align-self: flex-start; }
  .typing.active { display: flex; }
  .typing .bubble {
    background: white;
    border: 1px solid var(--gray-200);
    border-radius: 16px;
    border-bottom-left-radius: 4px;
    padding: 12px 20px;
    display: flex;
    gap: 4px;
  }
  .typing .dot-anim {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: var(--gray-400);
    animation: bounce 1.4s infinite ease-in-out;
  }
  .typing .dot-anim:nth-child(1) { animation-delay: 0s; }
  .typing .dot-anim:nth-child(2) { animation-delay: 0.2s; }
  .typing .dot-anim:nth-child(3) { animation-delay: 0.4s; }
  @keyframes bounce {
    0%, 80%, 100% { transform: translateY(0); }
    40% { transform: translateY(-6px); }
  }

  /* ── Input area ── */
  .input-area {
    padding: 16px 24px;
    background: white;
    border-top: 1px solid var(--gray-200);
    display: flex;
    gap: 10px;
    align-items: center;
    flex-shrink: 0;
  }
  .lang-select {
    padding: 8px;
    border: 1px solid var(--gray-200);
    border-radius: 8px;
    font-size: 13px;
    background: white;
    color: var(--gray-800);
    cursor: pointer;
    flex-shrink: 0;
  }
  .input-area input {
    flex: 1;
    padding: 10px 16px;
    border: 1px solid var(--gray-200);
    border-radius: 24px;
    font-size: 14px;
    outline: none;
    transition: border-color 0.2s;
  }
  .input-area input:focus { border-color: var(--teal); }
  .send-btn {
    width: 40px; height: 40px;
    border-radius: 50%;
    border: none;
    background: var(--navy);
    color: white;
    cursor: pointer;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    transition: background 0.2s;
  }
  .send-btn:hover { background: var(--teal); }
  .send-btn:disabled { background: var(--gray-400); cursor: not-allowed; }
  .send-btn svg { width: 18px; height: 18px; }

  /* ── Welcome ── */
  .welcome {
    text-align: center;
    padding: 40px 20px;
    color: var(--gray-600);
  }
  .welcome h2 { color: var(--navy); margin-bottom: 8px; font-size: 20px; }
  .welcome p { font-size: 13px; max-width: 500px; margin: 0 auto 20px; line-height: 1.5; }
  .suggestions {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
  }
  .suggestion {
    padding: 8px 14px;
    border: 1px solid var(--gray-200);
    border-radius: 20px;
    font-size: 12px;
    color: var(--navy);
    cursor: pointer;
    background: white;
    transition: all 0.2s;
  }
  .suggestion:hover { background: var(--navy); color: white; border-color: var(--navy); }
</style>
</head>
<body>

<!-- Header -->
<div class="header">
  <div>
    <h1>PathoIntern Assistant</h1>
    <div class="subtitle">Bilingual RAG Chatbot (EN/FR) &middot; Local Prototype</div>
  </div>
  <span class="badge">Non-Diagnostic</span>
</div>

<!-- Disclaimer -->
<div class="disclaimer">
  This assistant provides general information about PathoIntern only. It is NOT a diagnostic tool and cannot provide medical advice.
</div>

<!-- Chat area -->
<div class="chat-area" id="chatArea">
  <div class="welcome" id="welcome">
    <h2>Ask me anything about PathoIntern</h2>
    <p>I can answer questions about the project, research papers, architecture, scoring system, team, and more — in English or French.</p>
    <div class="suggestions">
      <button class="suggestion" onclick="sendSuggestion(this)">What is PathoIntern?</button>
      <button class="suggestion" onclick="sendSuggestion(this)">How does scoring work?</button>
      <button class="suggestion" onclick="sendSuggestion(this)">Qu'est-ce que CTransPath?</button>
      <button class="suggestion" onclick="sendSuggestion(this)">Who built this?</button>
      <button class="suggestion" onclick="sendSuggestion(this)">Comment obtenir un compte?</button>
      <button class="suggestion" onclick="sendSuggestion(this)">What research papers support this?</button>
    </div>
  </div>

  <!-- Typing indicator -->
  <div class="message bot typing" id="typing">
    <div class="bubble">
      <div class="dot-anim"></div>
      <div class="dot-anim"></div>
      <div class="dot-anim"></div>
    </div>
  </div>
</div>

<!-- Input area -->
<div class="input-area">
  <select class="lang-select" id="langSelect">
    <option value="auto">Auto</option>
    <option value="en">EN</option>
    <option value="fr">FR</option>
  </select>
  <input type="text" id="msgInput" placeholder="Ask about PathoIntern..." autocomplete="off" />
  <button class="send-btn" id="sendBtn" onclick="sendMessage()">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>
    </svg>
  </button>
</div>

<script>
const chatArea = document.getElementById('chatArea');
const msgInput = document.getElementById('msgInput');
const sendBtn  = document.getElementById('sendBtn');
const typing   = document.getElementById('typing');
const welcome  = document.getElementById('welcome');
const langSel  = document.getElementById('langSelect');
let msgCount = 0;

msgInput.addEventListener('keydown', e => { if (e.key === 'Enter' && !sendBtn.disabled) sendMessage(); });

function sendSuggestion(el) {
  msgInput.value = el.textContent;
  sendMessage();
}

function getConfClass(score) {
  if (score >= 0.7) return 'conf-high';
  if (score >= 0.5) return 'conf-good';
  if (score >= 0.35) return 'conf-moderate';
  return 'conf-low';
}

function getConfLabel(score) {
  if (score >= 0.7) return 'High';
  if (score >= 0.5) return 'Good';
  if (score >= 0.35) return 'Moderate';
  return 'Low';
}

function addUserMessage(text) {
  if (welcome) welcome.style.display = 'none';
  const div = document.createElement('div');
  div.className = 'message user';
  div.innerHTML = `<div class="bubble">${escapeHtml(text)}</div>`;
  chatArea.insertBefore(div, typing);
  scrollToBottom();
}

function addBotMessage(data) {
  const id = 'src-' + (msgCount++);
  const confClass = getConfClass(data.confidence);
  const confLabel = getConfLabel(data.confidence);
  const confPct   = (data.confidence * 100).toFixed(1);

  let sourcesHtml = '';
  if (data.sources && data.sources.length > 0) {
    const items = data.sources.map(s =>
      `<div class="source-item"><span class="source-cat">${s.category}</span> — ${escapeHtml(s.question)} <span style="color:#aaa">(${(s.score*100).toFixed(1)}%)</span></div>`
    ).join('');
    sourcesHtml = `
      <button class="sources-toggle" onclick="document.getElementById('${id}').classList.toggle('open')">Show sources (${data.sources.length})</button>
      <div class="sources-panel" id="${id}">${items}</div>
    `;
  }

  const div = document.createElement('div');
  div.className = 'message bot';
  div.innerHTML = `
    <div class="bubble">${escapeHtml(data.response)}</div>
    <div class="meta-row">
      <span class="confidence-badge ${confClass}"><span class="dot"></span>${confLabel} ${confPct}%</span>
      <span class="lang-tag">${data.language}</span>
      <span class="meta-tag">${data.latency}s</span>
      ${data.used_llm ? '' : '<span class="meta-tag">(fallback)</span>'}
    </div>
    ${sourcesHtml}
  `;
  chatArea.insertBefore(div, typing);
  scrollToBottom();
}

async function sendMessage() {
  const text = msgInput.value.trim();
  if (!text) return;

  msgInput.value = '';
  sendBtn.disabled = true;
  addUserMessage(text);
  typing.classList.add('active');
  scrollToBottom();

  try {
    const lang = langSel.value === 'auto' ? null : langSel.value;
    const resp = await fetch('/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message: text, language: lang }),
    });
    const data = await resp.json();
    addBotMessage(data);
  } catch (err) {
    addBotMessage({
      response: 'Error: Could not reach the server. Is the pipeline still running?',
      language: 'en', sources: [], confidence: 0, latency: 0, used_llm: false,
    });
  } finally {
    typing.classList.remove('active');
    sendBtn.disabled = false;
    msgInput.focus();
  }
}

function scrollToBottom() {
  chatArea.scrollTop = chatArea.scrollHeight;
}

function escapeHtml(text) {
  const d = document.createElement('div');
  d.textContent = text;
  return d.innerHTML;
}
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
async def serve_ui():
    return CHAT_HTML

print(f"Chat UI registered at /")


# ## 5. Launch Server
# 
# Starts uvicorn in a background thread and opens your browser.

# In[5]:


import threading
import webbrowser
import uvicorn


def run_server():
    uvicorn.run(app, host="127.0.0.1", port=SERVER_PORT, log_level="warning")


server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()

import time; time.sleep(1)  # let server start

url = f"http://127.0.0.1:{SERVER_PORT}"
webbrowser.open(url)

print(f"Server running at {url}")
print(f"Chat UI opened in your browser.")
print(f"\nThe server runs as long as this notebook kernel is alive.")
print(f"To stop: Kernel > Interrupt or Kernel > Restart.")


# ## 6. Quick Test from Notebook
# 
# You can also test the API directly from here while the UI is running.

# In[6]:


import requests

def test_query(msg, lang=None):
    r = requests.post(f"http://127.0.0.1:{SERVER_PORT}/chat",
                      json={"message": msg, "language": lang})
    d = r.json()
    conf_pct = f"{d['confidence']*100:.1f}%"
    print(f"Q: {msg}")
    print(f"A: {d['response'][:200]}")
    print(f"   [conf: {conf_pct}, lang: {d['language']}, latency: {d['latency']}s, llm: {d['used_llm']}]")
    print()

test_query("What is PathoIntern?")
test_query("Qu'est-ce que CTransPath?")
test_query("How do I cook pasta?")  # out of scope


if __name__ == "__main__":
    import time
    print("Application is running. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(100)
    except KeyboardInterrupt:
        print("Shutting down.")
