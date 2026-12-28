# Research Desk
A single CrewAI agent that searches DuckDuckGo and writes a report with Gemini.

## Run on your computer (Python 3.12)
    python -m venv .venv
    .venv\Scripts\activate        # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    # copy .streamlit/secrets.toml.example to .streamlit/secrets.toml and add your key
    streamlit run app.py

## Deploy
On share.streamlit.io: Create app, pick this repo, main file `app.py`.
In Advanced settings choose Python 3.12 and paste your GEMINI_API_KEY line into Secrets.
