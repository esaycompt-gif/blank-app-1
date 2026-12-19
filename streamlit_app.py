import streamlit as st
import requests
import re

# =====================================
# CONFIGURATION
# =====================================

st.set_page_config(
    page_title="HERVE AI",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Lecture des clés : priorité aux "Secrets" Streamlit, sinon valeurs par défaut
def get_secret(name, default=""):
    try:
        return st.secrets[name]
    except Exception:
        return default

FISH_API_KEY = get_secret("FISH_API_KEY", "")
OPENROUTER_API_KEY = get_secret("OPENROUTER_API_KEY", "")
FISH_MODEL = get_secret("FISH_MODEL", "s3-pro-free")
OPENROUTER_MODEL = get_secret("OPENROUTER_MODEL", "openrouter/free")
VOICE_ID = get_secret("VOICE_ID", "")
WA_NUMBER = get_secret("WA_NUMBER", "243810416292")

SYSTEM_PROMPT = (
    "Tu es HERVE AI, un assistant intelligent personnel. "
    "Tu parles toujours en français, sauf demande contraire. "
    "Tu es poli, intelligent, pédagogique et naturel. "
    "Tes réponses sont claires et faciles à comprendre. "
    "Tu aides en informatique, programmation, technologie "
    "et dans la vie quotidienne. "
    "Évite les réponses inutilement longues."
)

MAX_HISTORY = 20

# =====================================
# STYLE (CSS personnalisé dans Streamlit)
# =====================================

st.markdown(
    """
    <style>
    .stApp { background: #0f171c; color: #e6eef1; }
    .hero {
        display: flex; align-items: center; gap: 12px;
        padding: 10px 4px 16px;
    }
    .hero .logo {
        width: 40px; height: 40px; border-radius: 12px;
        background: #3fb6c4; color: #06242a;
        display: flex; align-items: center; justify-content: center;
        font-weight: 700; font-size: 18px;
    }
    .hero h1 { margin: 0; font-size: 18px; }
    .hero p { margin: 0; font-size: 12px; color: #8d9fa9; }
    .bubble-user {
        background: #1d6f7b; color: #fff;
        padding: 10px 14px; border-radius: 16px 16px 4px 16px;
        margin: 6px 0; max-width: 85%; margin-left: auto;
        white-space: pre-wrap;
    }
    .bubble-ai {
        background: #18232a; color: #e6eef1;
        border: 1px solid #263640;
        padding: 10px 14px; border-radius: 16px 16px 16px 4px;
        margin: 6px 0; max-width: 90%;
        white-space: pre-wrap;
    }
    .bubble-error {
        background: #3a1f1d; color: #ef8a80;
        padding: 10px 14px; border-radius: 12px;
        margin: 6px 0; max-width: 90%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# =====================================
# ETAT DE LA SESSION
# =====================================

if "messages" not in st.session_state:
    st.session_state.messages = []

# =====================================
# EN-TETE
# =====================================

st.markdown(
    """
    <div class="hero">
        <div class="logo">H</div>
        <div>
            <h1>HERVE AI</h1>
            <p>Assistant intelligent en français</p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =====================================
# SIDEBAR : réglages / reset
# =====================================

with st.sidebar:
    st.header("Réglages")
    if not OPENROUTER_API_KEY.startswith("sk-or-"):
        st.error("Ajoutez OPENROUTER_API_KEY dans les Secrets Streamlit.")
    else:
        st.success("Clé OpenRouter détectée.")
    if FISH_API_KEY:
        st.info("Voix Fish Audio activée.")
    else:
        st.info("Voix : navigateur (pas de clé Fish).")

    if st.button("🗑️ Nouvelle conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# =====================================
# AFFICHAGE DES MESSAGES
# =====================================

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def format_markdown_to_html(text):
    """Petite conversion pour éviter les injections et garder code/gras."""
    html = esc(text)
    html = re.sub(r"```(?:[\w+-]*\n)?([\s\S]*?)```",
                  lambda m: "<pre><code>" + m.group(1).rstrip("\n") + "</code></pre>",
                  html)
    html = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", html)
    html = re.sub(r"\*\*([^*\n]+)\*\*", r"<strong>\1</strong>", html)
    return html

def plain_for_speech(text):
    text = re.sub(r"```[\s\S]*?```", " (code) ", text)
    text = re.sub(r"[*_`#>~]", "", text)
    return re.sub(r"\s+", " ", text).strip()

def whatsapp_link(text):
    body = "HERVE AI :\n" + text
    if len(body) > 1800:
        body = body[:1800] + "…"
    import urllib.parse
    enc = urllib.parse.quote(body)
    if WA_NUMBER:
        num = re.sub(r"\D", "", WA_NUMBER).lstrip("00")
        return f"https://wa.me/{num}?text={enc}"
    return f"https://wa.me/?text={enc}"

def speak_with_tts(text):
    """Appel direct Fish Audio (côté serveur Streamlit)."""
    if not FISH_API_KEY:
        return None
    payload = {"text": plain_for_speech(text), "format": "mp3"}
    if VOICE_ID:
        payload["reference_id"] = VOICE_ID
    try:
        r = requests.post(
            "https://api.fish.audio/v1/tts",
            headers={
                "Authorization": "Bearer " + FISH_API_KEY,
                "Content-Type": "application/json",
                "model": FISH_MODEL,
            },
            json=payload,
            timeout=120,
        )
        if r.status_code == 200:
            return r.content
        return None
    except Exception:
        return None

def render_message(msg):
    role = msg["role"]
    content = msg["content"]
    if role == "user":
        st.markdown(f'<div class="bubble-user">{esc(content)}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            f'<div class="bubble-ai">{format_markdown_to_html(content)}</div>',
            unsafe_allow_html=True,
        )
        # outils sous la réponse
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            audio = st.session_state.get(f"audio_{msg.get('id')}")
            if audio:
                st.audio(audio, format="audio/mpeg")
        with col2:
            st.link_button("📲 WhatsApp", whatsapp_link(content), use_container_width=True)
        with col3:
            if st.button("🔊 Lire", key=f"tts_{msg.get('id')}", use_container_width=True):
                with st.spinner("Génération de la voix…"):
                    data = speak_with_tts(content)
                if data:
                    st.session_state[f"audio_{msg.get('id')}"] = data
                    st.rerun()
                else:
                    st.warning("Voix Fish indisponible (pas de clé ou erreur).")

for i, m in enumerate(st.session_state.messages):
    if "id" not in m:
        m["id"] = i
    render_message(m)

# =====================================
# ZONE DE SAISIE
# =====================================

st.markdown("---")

if "input_key" not in st.session_state:
    st.session_state.input_key = 0

with st.form(key=f"chat_form_{st.session_state.input_key}", clear_on_submit=True):
    user_text = st.text_area(
        "Votre message",
        placeholder="Écrivez votre message…",
        height=80,
        label_visibility="collapsed",
    )
    send = st.form_submit_button("Envoyer ➤", use_container_width=True)

# =====================================
# ENVOI
# =====================================

if send and user_text.strip():
    if not OPENROUTER_API_KEY.startswith("sk-or-"):
        st.error("Configurez OPENROUTER_API_KEY dans les Secrets Streamlit.")
    else:
        user_text = user_text.strip()
        st.session_state.messages.append({
            "role": "user", "content": user_text, "id": len(st.session_state.messages)
        })

        history = [{"role": "system", "content": SYSTEM_PROMPT}] + [
            {"role": m["role"], "content": m["content"]}
            for m in st.session_state.messages[-MAX_HISTORY:]
        ]

        with st.spinner("HERVE AI réfléchit…"):
            try:
                r = requests.post(
                    "https://openrouter.ai/api/v1/chat/completions",
                    headers={
                        "Authorization": "Bearer " + OPENROUTER_API_KEY,
                        "Content-Type": "application/json",
                        "X-Title": "HERVE AI VOICE STUDIO",
                    },
                    json={
                        "model": OPENROUTER_MODEL,
                        "messages": history,
                        "temperature": 0.7,
                    },
                    timeout=90,
                )
                if r.status_code != 200:
                    raise Exception("OpenRouter : " + r.text[:300])
                data = r.json()
                answer = data["choices"][0]["message"]["content"]
            except Exception as e:
                answer = None
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": "❌ Erreur : " + str(e),
                    "id": len(st.session_state.messages),
                })
                st.rerun()

        if answer:
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "id": len(st.session_state.messages),
            })
            st.session_state.input_key += 1
            st.rerun()    + f"    'photo': {d['photo']!r},\n}}", language="python")
