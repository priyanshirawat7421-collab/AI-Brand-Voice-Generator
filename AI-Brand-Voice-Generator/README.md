# ✨ AI Brand Voice Generator

An intelligent marketing content generator powered by Google's Gemini generative AI.

The application analyzes a brand's sample writing and creates original content that follows
the brand's tone, vocabulary, rhythm, emotional attitude and communication style.

## Features

- Brand voice analysis from sample texts
- Tone, style, emotion and vocabulary detection
- Instagram and LinkedIn posts
- Marketing emails
- Taglines
- Ad headlines
- Blog introductions
- Product descriptions
- Download generated content as TXT
- Streamlit user interface
- Optional FastAPI REST API
- Gemini generative AI integration
- Prompt-engineering based brand voice reproduction

## Tech Stack

- Python
- Streamlit
- Google Gemini API
- FastAPI
- LangChain
- Pydantic

## Run Locally

### 1. Create a virtual environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure Gemini API key

PowerShell:

```powershell
$env:GEMINI_API_KEY="YOUR_GEMINI_API_KEY"
```

Or create a local `.env` file:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Never commit API keys to GitHub.

### 4. Start Streamlit

```bash
streamlit run app.py
```

The app will normally open at:

```text
http://localhost:8501
```

## FastAPI (Optional)

Run:

```bash
uvicorn api:app --reload
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Deploy on Streamlit Cloud

1. Push this project to GitHub.
2. Create a Streamlit Cloud application from the repository.
3. Select `app.py` as the main file.
4. Add this secret in Streamlit Cloud:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

5. Deploy.

Your final demo URL will look similar to:

```text
https://your-project-name.streamlit.app
```

Use that URL in SkillWallet's **Demo URL** field.

## Security

Do not upload `.env`, API keys, passwords or `secrets.toml` to GitHub.
