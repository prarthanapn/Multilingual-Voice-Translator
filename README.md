# Multilingual Voice Translator (Streamlit)

A Streamlit app that records speech, transcribes it, translates it, and generates translated speech using Sarvam APIs.

## Features
- Record audio in the browser
- Speech-to-text
- Translation
- Text-to-speech playback

## Sarvam Services Used
- Speech-to-Text (Saaras)
- Translation API
- Text-to-Speech (Bulbul)

## Setup

### 1) Create a virtual environment (optional)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies
```powershell
pip install streamlit requests python-dotenv
```

### 3) Configure API key
Create a `.env` file in the project root:
```
SARVAM_API_KEY=your_api_key_here
```

## Run
```powershell
streamlit run app.py
```

## Deploy on Render
1. Push this repo to GitHub.
2. In Render, create a new **Web Service** and connect your GitHub repo.
3. Use these settings:
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
4. Add an environment variable in Render:
   - `SARVAM_API_KEY` = your API key
5. Deploy.

## Notes
- Audio files (`input_audio.wav`, `translated_audio.wav`) are generated at runtime and ignored by git.
- Valid `speaker` values are enforced by the API; choose from the dropdown in the app.

## Repo
https://github.com/prarthanapn/Multilingual-Voice-Translator
