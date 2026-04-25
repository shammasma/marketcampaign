# CampaignGPT Project Notes

## Project Overview
**CampaignGPT** is a Streamlit-based chatbot that helps businesses generate structured marketing campaigns, ad copy, social media captions, and growth ideas using the Ollama LLM (llama3 model).

**Tech Stack:**
- Python 3.14 (Windows `py` command)
- Streamlit (web UI framework)
- Ollama (local LLM runtime)
- llama3 model (7B parameters)

---

## Architecture & Components

### 1. **prompt.txt** — System Prompt
- **Purpose:** Defines CampaignGPT's behavior and output format.
- **Key Rules:**
  - If business name AND product/service are both missing → ask exactly ONE follow-up question.
  - Otherwise → generate a structured marketing campaign.
- **Output Format:**
  ```
  📌 Campaign Title:
  🎯 Goal:
  👥 Target Audience:
  🔥 Ad Copy:
  📱 Social Media Caption:
  💡 3 Creative Campaign Ideas:
  ✅ Call-To-Action:
  ```

### 2. **ollama_chat.py** — Ollama Integration Module
**Function: `ask_ollama(user_message, prompt_path, timeout, attempts)`**

**How it works:**
1. Loads `prompt.txt` from disk (system prompt).
2. Combines system prompt + user message.
3. Calls `ollama run llama3` via subprocess.
4. Uses UTF-8 encoding to handle emoji characters on Windows.
5. Implements retry logic with exponential backoff on timeout.
6. Logs errors/timeouts to `ollama_error.log`.

**Key Features:**
- **Timeout:** Default 300s (configurable via `OLLAMA_TIMEOUT` env var).
- **Retries:** 4 attempts with 2^n second backoff between retries.
- **Encoding:** UTF-8 with error replacement to avoid UnicodeEncodeError on Windows.
- **Error Handling:** Returns `[Error]` or `[Ollama error]` prefixed messages on failure.
- **Logging:** Appends stderr and timeout logs to `ollama_error.log` for debugging.

**Usage Example:**
```python
from ollama_chat import ask_ollama

response = ask_ollama("Generate a campaign for a fitness app.")
print(response)
```

### 3. **app.py** — Streamlit UI
**Purpose:** Web interface for users to input business details and generate campaigns.

**Key Components:**

#### Form Inputs:
- **Business name** (optional text)
- **Product/Service description** (optional textarea)
- **Target audience** (optional text)
- **Tone** (selectbox: Professional, Casual, Playful, Bold, Minimal)
- **Additional details** (optional textarea)

#### Follow-up Flow:
If BOTH business name and product/service are empty:
1. Show warning message
2. Display single text input: "In one sentence, what is your product or service?"
3. User submits → use that as product description.
4. Generate campaign with partial info.

#### Normal Flow (info provided):
1. User fills at least one of business name or product.
2. Click "Generate Campaign".
3. Show spinner: "Generating campaign — contacting Ollama..."
4. Call `ask_ollama()` with structured user message.
5. If error detected → display `st.error()` with log file pointer.
6. Append to conversation history.

#### Session State:
- `st.session_state.history` maintains a list of (role, content) tuples.
- Displays history below the form.
- Persists across reruns within the Streamlit session.

### 4. **requirements.txt** — Dependencies
```
streamlit
```
Streamlit automatically installs all transitive dependencies (numpy, pandas, etc.).

---

## How It All Works Together

### Execution Flow
```
User opens app at http://localhost:8502
         ↓
    Streamlit UI renders form
         ↓
User fills fields + clicks "Generate Campaign"
         ↓
Python checks if business name AND product are empty
    ├─ YES → Ask follow-up question
    │   └─ User provides product → Build message + call ask_ollama()
    └─ NO → Build message from provided fields → Call ask_ollama()
         ↓
ask_ollama() loads prompt.txt + combines with user message
         ↓
Calls subprocess: ollama run llama3
         ↓
llama3 generates campaign (respects emoji format from prompt)
         ↓
Response returned to app.py
         ↓
If error: Show st.error() + log file pointer
If success: Display in history
         ↓
User sees structured campaign in conversation
```

### Message Structure
When the form is submitted with business name and product:
```
[system_prompt from prompt.txt]

User: Please generate a marketing campaign...
Business name: [user input]
Product/Service description: [user input]
Target audience: [user input]
Tone: [user input]
Additional details: [user input]
```

---

## Windows-Specific Challenges & Solutions

### Challenge 1: UnicodeEncodeError on Emoji
**Problem:** Windows PowerShell uses CP-1252 encoding by default. The system prompt contains emoji (📌, 🎯, etc.), causing `UnicodeEncodeError: 'charmap' codec can't encode character...`

**Solution:** 
- Set `encoding="utf-8"` and `errors="replace"` in `subprocess.run()`.
- This forces UTF-8 I/O with the Ollama CLI.

### Challenge 2: Ollama Timeouts
**Problem:** First-run model loads take 2+ minutes; 120s timeout was too aggressive.

**Solution:**
- Increased default timeout to 300s.
- Implemented retry logic: up to 4 attempts with exponential backoff (2^n seconds).
- Environment variable override: `$env:OLLAMA_TIMEOUT = '300'` in PowerShell.

### Challenge 3: Long Initial Spin-up
**Problem:** UI shows spinner indefinitely if Ollama is slow to load the model.

**Solution:**
- Added `st.spinner("Generating campaign — contacting Ollama...")` for visual feedback.
- Error display points user to `ollama_error.log` for diagnostics.

---

## Files & Their Locations

```
c:\Users\mrfah\OneDrive\Desktop\chatBot\
├── prompt.txt                  (System prompt for marketing assistant)
├── ollama_chat.py              (ask_ollama() function)
├── app.py                       (Streamlit UI)
├── requirements.txt             (Python dependencies)
├── README.md                    (Quick setup guide)
├── PROJECT_NOTES.md            (This file)
├── ollama_error.log            (Auto-generated: Ollama errors/timeouts)
└── __pycache__/                (Auto-generated: Python bytecode)
```

---

## Running the Project

### 1. Install Dependencies
```powershell
py -m pip install -r requirements.txt
```

### 2. Download Model (if not already present)
```powershell
ollama pull llama3:latest
```

### 3. Run the App
```powershell
py -m streamlit run app.py
```

The app will start on:
- **Local URL:** http://localhost:8502
- **Network URL:** http://192.168.1.16:8502 (or your machine's IP)

### 4. (Optional) Override Timeout
```powershell
$env:OLLAMA_TIMEOUT = '300'
py -m streamlit run app.py
```

---

## Testing & Debugging

### Direct Test (Command Line)
```powershell
py ollama_chat.py "Test message here"
```
This calls `ask_ollama()` directly, bypassing Streamlit, for quick debugging.

### Viewing Error Logs
```powershell
Get-Content ollama_error.log
```
Logs include:
- Timeout events with timestamp and attempt number.
- Ollama stderr warnings (if any).
- Return codes and error messages.

### Check Running Models
```powershell
ollama list
```
Output shows installed models and last modified time. If recently used, the model was loaded.

---

## Sample Campaign Output

**Input:**
- Business name: Coffee Shop
- Product: Specialty cold brew
- Target audience: Coffee lovers 25-45
- Tone: Professional

**Output (from llama3):**
```
📌 Campaign Title: Brewing Up Buzz: Specialty Cold Brew Promotion

🎯 Goal: Drive sales and increase customer engagement by promoting our unique specialty cold brew flavors.

👥 Target Audience: Coffee lovers aged 25-45 who frequent social media, particularly Instagram and Facebook.

🔥 Ad Copy: "Elevate your coffee game with our specialty cold brew! Try our unique flavors and experience the perfect blend of smooth and refreshing."

📱 Social Media Caption: "Ready for a caffeine boost? Our specialty cold brew is now available in 3 mouth-watering flavors! Share your favorite and tag us #ColdBrewLove"

💡 3 Creative Campaign Ideas:
1. "Flavor of the Week" series highlighting one specialty cold brew flavor.
2. Limited-time "Buy One Get One Free" offer for social media shares.
3. "Coffee & Chill" influencer partnership showcasing cold brew in relaxing settings.

✅ Call-To-Action: Visit us and try one of our unique specialty cold brew flavors today!
```

---

## Key Decisions & Rationale

| Decision | Rationale |
|----------|-----------|
| Use Ollama (local LLM) | No API costs, full control, works offline, llama3 is capable for marketing tasks. |
| Streamlit for UI | Easy to build, minimal boilerplate, sessions handle state automatically. |
| Single follow-up question | Simplicity + conversational UX; avoids overwhelming users with multiple required fields. |
| Retries + exponential backoff | First model load is slow (~2min); retries reduce flakiness without hammering Ollama. |
| Logging to `ollama_error.log` | Persistent diagnostics for debugging; not intrusive to UI. |
| UTF-8 subprocess encoding | Windows compatibility; emoji in prompt & output must be handled carefully. |

---

## Future Improvements

1. **Async Ollama Calls:** Use `asyncio` + `asyncsubprocess` to avoid blocking UI during long Ollama calls.
2. **Model Selection:** Add dropdown to choose between llama3, mistral, or other installed models.
3. **Campaign History Export:** Save generated campaigns to CSV/JSON for user records.
4. **Rate Limiting:** Prevent spam by limiting requests per session.
5. **Streaming Output:** Display Ollama response token-by-token as it generates (show live progress).
6. **Custom System Prompts:** Allow users to upload or edit the system prompt.
7. **Multi-language Support:** Translate prompts/UI to other languages.

---

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Ollama CLI not found" | Install Ollama from https://ollama.ai or ensure it's on PATH. |
| "Ollama call timed out" | Increase timeout: `$env:OLLAMA_TIMEOUT = '600'` |
| "UnicodeEncodeError" | Already fixed in `ollama_chat.py` with UTF-8 encoding. |
| Model not installed | Run `ollama pull llama3:latest` to download. |
| Spinner shows forever | Check `ollama_error.log` for reasons (timeout, memory, etc.). |
| Port 8502 in use | Streamlit auto-increments port; check console for actual URL. |

---

## Summary

**CampaignGPT** successfully integrates:
- **Local LLM (Ollama/llama3)** for marketing content generation.
- **Streamlit UI** for easy user interaction.
- **Robust error handling** with retries, logging, and UTF-8 I/O for Windows.
- **Smart follow-up logic** that asks exactly one clarifying question if needed.
- **Structured output** following a consistent format that's business-ready.

The project is fully functional, tested, and ready for local deployment.
