# CampaignGPT

CampaignGPT is a small Streamlit app that helps businesses generate marketing campaigns, ad copy, captions, and growth ideas using an Ollama LLM.

## Requirements
- Windows, VS Code (recommended)
- Python (use `py` to run commands)
- Ollama CLI installed and `ollama` available on PATH

## Install
Open PowerShell in the project folder and run:

```powershell
py -m pip install -r requirements.txt
```

## Run
Start the Streamlit app:

```powershell
py -m streamlit run app.py
```

Open http://localhost:8501 in your browser.

## Files
- `prompt.txt` — system prompt for the marketing assistant
- `ollama_chat.py` — `ask_ollama()` helper that calls `ollama run llama3`
- `app.py` — Streamlit UI
- `requirements.txt` — Python dependencies

## Notes
- The app calls the Ollama CLI: `ollama run llama3`. Ensure Ollama is installed and has the `llama3` model available.
- If both business name and product/service are missing, the app asks exactly one follow-up question (a single input) before generating a campaign.
 - The app calls the Ollama CLI: `ollama run llama3`. Ensure Ollama is installed and has the `llama3` model available.
 - If both business name and product/service are missing, the app asks exactly one follow-up question (a single input) before generating a campaign.
 - You can increase the Ollama call timeout by setting the `OLLAMA_TIMEOUT` environment variable (seconds). Example in PowerShell:

```powershell
$env:OLLAMA_TIMEOUT = '300'
py -m streamlit run app.py
```

 - Errors and timeouts from Ollama are appended to `ollama_error.log` in the project folder for debugging.