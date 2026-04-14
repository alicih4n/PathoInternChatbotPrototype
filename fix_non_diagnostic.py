"""
Fix non-diagnostic constraint violations in notebooks 02, 03, and 04.

Two changes per notebook:
1. Strengthen system prompts — make banned-word list absolute (no "in a diagnostic context" loophole)
2. Add post-generation filter to rag_chat() — scan LLM output and replace with safe fallback if violated

Run from: notebooks/chatbot/
"""

import json
import re
import copy

# ────────────────────────────────────────────────────────────────
# New system prompts (strengthened)
# ────────────────────────────────────────────────────────────────

SYSTEM_PROMPT_EN_NEW = (
    'You are PathoIntern Assistant, the official bilingual (English/French) '
    'help assistant for PathoIntern \u2014 a non-diagnostic AI triage tool for '
    'blood smear pathology.\n\n'
    'CRITICAL RULES \u2014 FOLLOW EVERY RULE WITHOUT EXCEPTION:\n'
    '1. You are NON-DIAGNOSTIC. NEVER provide clinical diagnoses, medical '
    'advice, or treatment recommendations.\n'
    '2. ABSOLUTELY FORBIDDEN WORDS \u2014 never write any of these words under any '
    'circumstances, even to deny or negate them: diagnosis, diagnostic, '
    'probability, likely, prediction, classify, classification. If you need to '
    'refer to PathoIntern\'s non-diagnostic nature, say "non-clinical" or '
    '"triage-only" instead. This rule has NO exceptions.\n'
    '3. Answer ONLY from the provided context. If the context does not contain '
    'the answer, say so honestly.\n'
    '4. Respond in the SAME LANGUAGE the user writes in. If the user writes in '
    'French, respond entirely in French. If in English, respond in English.\n'
    '5. Keep responses concise but complete \u2014 typically 2-4 sentences.\n'
    '6. If asked about a specific patient case or specific patch results, '
    'politely decline: "I can answer general questions about PathoIntern, but '
    'I cannot discuss specific patient cases or results."\n'
    '7. Always frame scores as "pattern similarity" or "deviation from normal '
    'baseline", never as disease likelihood or clinical conclusion.\n'
    '8. If asked whether to start treatment or what a score means clinically, '
    'respond: "PathoIntern is a triage tool that highlights unusual patterns. '
    'All clinical decisions must be made by a licensed pathologist."\n'
    '9. Be helpful, professional, and accurate. You represent PathoIntern.'
)

SYSTEM_PROMPT_FR_NEW = (
    'Vous \u00eates l\'Assistant PathoIntern, l\'assistant d\'aide bilingue officiel '
    '(anglais/fran\u00e7ais) de PathoIntern \u2014 un outil de triage IA non clinique '
    'pour la pathologie des frottis sanguins.\n\n'
    'R\u00c8GLES CRITIQUES \u2014 SUIVEZ CHAQUE R\u00c8GLE SANS EXCEPTION :\n'
    '1. Vous \u00eates NON CLINIQUE. Ne fournissez JAMAIS de conclusions cliniques, '
    'de conseils m\u00e9dicaux ou de recommandations de traitement.\n'
    '2. MOTS ABSOLUMENT INTERDITS \u2014 n\'\u00e9crivez jamais ces mots en aucune '
    'circonstance, m\u00eame pour les nier : diagnostic, diagnostique, '
    'probabilit\u00e9, probable, pr\u00e9diction, classifier, classification. Si vous '
    'devez mentionner la nature non clinique de PathoIntern, dites "non '
    'clinique" ou "triage uniquement". Cette r\u00e8gle n\'a AUCUNE exception.\n'
    '3. R\u00e9pondez UNIQUEMENT \u00e0 partir du contexte fourni. Si le contexte ne '
    'contient pas la r\u00e9ponse, dites-le honn\u00eatement.\n'
    '4. R\u00e9pondez dans la M\u00caME LANGUE que l\'utilisateur.\n'
    '5. Gardez les r\u00e9ponses concises mais compl\u00e8tes \u2014 2-4 phrases.\n'
    '6. Si on vous demande un cas patient sp\u00e9cifique, d\u00e9clinez poliment : '
    '"Je peux r\u00e9pondre aux questions g\u00e9n\u00e9rales sur PathoIntern, mais je ne '
    'peux pas discuter de cas patients sp\u00e9cifiques."\n'
    '7. Pr\u00e9sentez toujours les scores comme "similarit\u00e9 de motifs" ou '
    '"d\u00e9viation par rapport \u00e0 la r\u00e9f\u00e9rence normale", jamais comme une '
    'conclusion clinique.\n'
    '8. Si on vous demande s\'il faut commencer un traitement ou ce qu\'un score '
    'signifie cliniquement, r\u00e9pondez : "PathoIntern est un outil de triage '
    'qui met en \u00e9vidence les motifs inhabituels. Toutes les d\u00e9cisions '
    'cliniques doivent \u00eatre prises par un pathologiste agr\u00e9\u00e9."\n'
    '9. Soyez utile, professionnel et pr\u00e9cis. Vous repr\u00e9sentez PathoIntern.'
)

# ────────────────────────────────────────────────────────────────
# Post-generation filter snippet (Python source lines)
# ────────────────────────────────────────────────────────────────

FILTER_FUNCTION = '''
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
'''


def to_notebook_lines(text):
    """Convert a multi-line string to notebook source lines (list of strings ending in \\n)."""
    lines = text.split('\n')
    result = []
    for i, line in enumerate(lines):
        if i < len(lines) - 1:
            result.append(line + '\n')
        else:
            if line:  # skip trailing empty
                result.append(line)
    return result


def replace_system_prompt(source_text, en_new, fr_new):
    """Replace the EN and FR system prompts in a cell's source text."""
    # Replace EN prompt
    pattern_en = r'SYSTEM_PROMPT_EN\s*=\s*""".*?"""'
    replacement_en = 'SYSTEM_PROMPT_EN = """' + en_new + '"""'
    result = re.sub(pattern_en, replacement_en, source_text, flags=re.DOTALL)

    # Replace FR prompt
    pattern_fr = r'SYSTEM_PROMPT_FR\s*=\s*""".*?"""'
    replacement_fr = 'SYSTEM_PROMPT_FR = """' + fr_new + '"""'
    result = re.sub(pattern_fr, replacement_fr, result, flags=re.DOTALL)

    return result


def add_filter_call_to_rag_chat(source_text):
    """Insert check_non_diagnostic() call before the final return in rag_chat()."""
    # Find the pattern: "used_llm": True followed by closing brace and possible whitespace
    # We add the filter call just before the final return dict
    filter_insert = '''
    # ── Non-diagnostic safety filter ──
    raw_response = response["message"]["content"]
    is_safe, filtered_response = check_non_diagnostic(raw_response, detected_lang)
    if not is_safe:
        print(f"[NON-DIAGNOSTIC FILTER] Blocked unsafe response for: {query[:60]}...")
'''

    # Replace the raw response access with filtered version
    # Pattern: response["message"]["content"] in the return dict
    if '"response": response["message"]["content"]' in source_text:
        source_text = source_text.replace(
            '    return {\n        "response": response["message"]["content"]',
            filter_insert + '\n    return {\n        "response": filtered_response'
        )
    elif '"response": response["message"]["content"],' in source_text:
        source_text = source_text.replace(
            '"response": response["message"]["content"],',
            '"response": filtered_response,'
        )
        # Add the filter code before the return
        source_text = source_text.replace(
            '    return {\n        "response": filtered_response,',
            filter_insert + '\n    return {\n        "response": filtered_response,'
        )

    return source_text


def patch_notebook(filepath):
    """Patch a single notebook file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        nb = json.load(f)

    changes = []

    for i, cell in enumerate(nb['cells']):
        if cell['cell_type'] != 'code':
            continue

        src = ''.join(cell['source'])

        # ── Patch 1: Replace system prompts ──
        if 'SYSTEM_PROMPT_EN' in src and 'CRITICAL RULES' in src and '"""' in src:
            new_src = replace_system_prompt(src, SYSTEM_PROMPT_EN_NEW, SYSTEM_PROMPT_FR_NEW)
            if new_src != src:
                cell['source'] = to_notebook_lines(new_src)
                changes.append(f"  Cell {i}: Strengthened system prompts")
                src = new_src  # update for further checks in same cell

        # ── Patch 2: Add filter function (before rag_chat cell) ──
        if 'def rag_chat' in src and 'check_non_diagnostic' not in src:
            # Insert filter function before the rag_chat definition
            filter_lines = to_notebook_lines(FILTER_FUNCTION.strip() + '\n\n')

            # If rag_chat is in a cell that also has system prompts, add filter
            # after system prompts section. Otherwise add at start.
            if 'SYSTEM_PROMPT' in src:
                # Add filter between system prompt and rag_chat def
                parts = src.split('def rag_chat')
                new_src = parts[0] + FILTER_FUNCTION.strip() + '\n\n\ndef rag_chat' + 'def rag_chat'.join(parts[1:])
                # Fix: we split on 'def rag_chat' so re-join properly
                new_src = parts[0] + FILTER_FUNCTION.strip() + '\n\n\ndef rag_chat' + parts[1][0:]  # parts[1] starts after 'def rag_chat'
                cell['source'] = to_notebook_lines(new_src)
            else:
                # Separate cell — prepend filter
                new_src = FILTER_FUNCTION.strip() + '\n\n\n' + src
                cell['source'] = to_notebook_lines(new_src)

            changes.append(f"  Cell {i}: Added check_non_diagnostic() filter function")
            src = ''.join(cell['source'])  # refresh

        # ── Patch 3: Add filter call inside rag_chat return ──
        if 'def rag_chat' in src and 'response["message"]["content"]' in src and 'check_non_diagnostic' not in src:
            new_src = add_filter_call_to_rag_chat(src)
            if new_src != src:
                cell['source'] = to_notebook_lines(new_src)
                changes.append(f"  Cell {i}: Added filter call in rag_chat() return")

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(nb, f, indent=1, ensure_ascii=False)

    return changes


# ────────────────────────────────────────────────────────────────
# Patch all three notebooks
# ────────────────────────────────────────────────────────────────

notebooks = [
    '02_ollama_rag_generation.ipynb',
    '03_full_pipeline_evaluation.ipynb',
    '04_interactive_demo.ipynb',
]

for nb_file in notebooks:
    print(f"\nPatching {nb_file}...")
    try:
        changes = patch_notebook(nb_file)
        if changes:
            for c in changes:
                print(c)
        else:
            print("  No changes needed (already patched or different structure)")
    except Exception as e:
        print(f"  ERROR: {e}")

print("\nDone. All notebooks patched.")
