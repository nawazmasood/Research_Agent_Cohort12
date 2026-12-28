"""Streamlit interface. Run with: streamlit run app.py"""
import streamlit as st

from agent import DEPTHS, research

st.set_page_config(page_title="Research Desk", page_icon="🔎", layout="centered")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Literata:wght@400;700&family=Figtree:wght@400;600&display=swap');
.stApp p, .stApp input, .stApp button, .stApp label {font-family:'Figtree',sans-serif;}
.stApp h1, .stApp h2, .stApp h3 {font-family:'Literata',serif; color:#14213D;}
.hero {padding:1.5rem 0 1rem; border-bottom:2px solid #14213D; margin-bottom:1.5rem;}
.hero h1 {font-size:clamp(2.2rem,7vw,3.6rem); margin:0; padding:0;
  background:linear-gradient(transparent 62%, #FFE45C 62%); display:inline;}
.hero p {font-size:1.1rem; margin:.8rem 0 0; color:#46536F;}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {border-radius:6px; font-weight:600;}
[data-testid="stForm"] {background:#fff; border:1px solid #D5DCEA; box-shadow:6px 6px 0 #DCE3F5;}
</style>
<div class="hero"><h1>Research Desk</h1>
<p>Type a topic. An AI researcher searches the web and writes you a report with sources.</p></div>
""", unsafe_allow_html=True)

st.session_state.setdefault("history", [])
st.session_state.setdefault("current", None)
st.session_state.setdefault("topic", "")


def secret_key() -> str:
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except FileNotFoundError:
        return ""


with st.sidebar:
    st.header("Settings")
    own_key = st.text_input("Your Gemini API key (optional)", type="password",
                            help="Use your own free key from aistudio.google.com if the shared one is busy.")
    if st.session_state.history:
        st.header("Your reports")
        for i, item in enumerate(reversed(st.session_state.history)):
            if st.button(item["topic"][:40], key=f"h{i}", use_container_width=True):
                st.session_state.current = item


def use_example(text: str):
    st.session_state.topic = text


st.caption("Try an example")
examples = ["Solar energy in Pakistan", "How AI is changing education", "Benefits of sleep"]
for column, example in zip(st.columns(3), examples):
    column.button(example, on_click=use_example, args=(example,), use_container_width=True)

with st.form("research"):
    topic = st.text_input("Research topic", key="topic", max_chars=200,
                          placeholder="For example: the future of electric bikes")
    depth = st.radio("Report length", list(DEPTHS), index=1, horizontal=True)
    start = st.form_submit_button("Write my report", type="primary", use_container_width=True)

if start:
    api_key = own_key or secret_key()
    if not topic.strip():
        st.warning("Type a topic first.")
    elif not api_key:
        st.error("No API key found. Add one in the sidebar, or add GEMINI_API_KEY to Secrets.")
    else:
        with st.status("Researching your topic. This can take a few minutes.", expanded=True) as status:
            try:
                result = research(topic.strip(), depth, api_key,
                                  on_model=lambda m: st.write(f"Searching and writing with `{m}`"))
            except Exception as error:
                status.update(label="The report could not be written", state="error")
                st.error(f"{error}")
                st.info("Wait a minute and try again, or add your own API key in the sidebar.")
            else:
                status.update(label="Report ready", state="complete", expanded=False)
                st.session_state.current = result
                st.session_state.history.append(result)

current = st.session_state.current
if current:
    report_tab, sources_tab = st.tabs(["Report", f"Sources found ({len(current['sources'])})"])
    with report_tab:
        st.caption(f"Written by {current['model']}. AI can make mistakes, so check important facts.")
        with st.container(border=True):
            st.markdown(current["report"])
        st.download_button("Download report", current["report"], file_name="research_report.md",
                           mime="text/markdown", use_container_width=True)
    with sources_tab:
        for url, title in current["sources"].items():
            st.link_button(title[:90], url, use_container_width=True)
