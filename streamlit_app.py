from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="Studio Pro",
    page_icon="🎨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
header[data-testid="stHeader"], footer, #MainMenu {display:none !important;}
.stApp, [data-testid="stAppViewContainer"] {background:#282828 !important;}
.block-container {padding:0 !important; max-width:100% !important;}
[data-testid="stVerticalBlock"] {gap:0 !important;}
iframe {border:0 !important; display:block;}
</style>
""",
    unsafe_allow_html=True,
)

EDITOR_HTML = (Path(__file__).parent / "editor.html").read_text(encoding="utf-8")

if hasattr(st, "iframe"):
    st.iframe(EDITOR_HTML, height=860)
else:
    import streamlit.components.v1 as components

    components.html(EDITOR_HTML, height=860, scrolling=False)
