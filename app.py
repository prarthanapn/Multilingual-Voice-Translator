import streamlit as st
import requests
import os
import io
import wave
import base64
from dotenv import load_dotenv

# Load API key
load_dotenv()
API_KEY = os.getenv("SARVAM_API_KEY")

st.set_page_config(page_title="Sarvam Voice Translator", layout="wide")
st.markdown(
    """
    <style>
      :root {
        --bg: #0f1115;
        --panel: #161a22;
        --panel-2: #1b212b;
        --ink: #f5f5f5;
        --muted: #b4b8c1;
        --accent: #6ee7b7;
        --accent-2: #60a5fa;
        --border: #2a3342;
      }
      .stApp {
        background: radial-gradient(1200px 600px at 10% -10%, #1f2937 0%, #0f1115 55%) fixed;
        color: var(--ink);
      }
      .block-container { max-width: 1100px; padding-top: 2.5rem; }
      .hero {
        background: linear-gradient(135deg, #0b1220 0%, #111827 55%, #0f172a 100%);
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 22px 24px;
        box-shadow: 0 16px 40px rgba(0,0,0,.35);
      }
      .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        letter-spacing: -.4px;
        margin-bottom: .2rem;
      }
      .hero-sub { color: var(--muted); }
      .section-title {
        text-transform: uppercase;
        letter-spacing: .16em;
        font-size: .75rem;
        color: var(--accent);
        margin: 1.4rem 0 .5rem;
        font-weight: 700;
      }
      div[data-testid="stSelectbox"] > div {
        background: var(--panel);
        border: 1px solid var(--border);
        border-radius: 12px;
      }
      div[data-testid="stSelectbox"] label { color: var(--muted); font-weight: 600; }
      div[data-testid="stAudio"] {
        background: var(--panel-2);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 12px;
      }
      .stMarkdown, .stText, .stCaption { color: var(--ink); }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="hero-title">Multilingual Voice Translator</div>
      <div class="hero-sub">Record speech, translate instantly, and play the translated voice.</div>
    </div>
    """,
    unsafe_allow_html=True,
)



# ------------------------
# Language selection
# ------------------------

st.markdown('<div class="section-title">Setup</div>', unsafe_allow_html=True)
controls_left, controls_right = st.columns([3, 2], gap="large")

with controls_left:
    st.markdown("### Languages")

    source_lang = st.selectbox(
        "Source Language",
        ["hi-IN", "ta-IN", "te-IN", "kn-IN", "ml-IN"]
    )

    target_lang = st.selectbox(
        "Target Language",
        ["en-IN", "hi-IN", "ta-IN", "te-IN"]
    )

with controls_right:
    st.markdown("### Voice")

    speaker = st.selectbox(
        "Voice",
        ["vidya", "anushka", "arya", "abhilash", "karun", "hitesh"]
    )

st.markdown('<div class="section-title">Record</div>', unsafe_allow_html=True)
st.markdown("### Record your voice")

audio_file = st.audio_input("Click to record")

# Ensure variables exist across reruns to avoid NameError on partial runs
transcription = ""

# ------------------------
# When audio is recorded
# ------------------------

if audio_file is not None:
    # Persist the recorded audio to disk first; Streamlit's in-memory
    # MediaFile can be missing across reruns.
    audio_bytes = audio_file.getvalue()
    st.caption(f"Recorded bytes: {len(audio_bytes)}")

    # Save recorded audio
    with open("input_audio.wav", "wb") as f:
        f.write(audio_bytes)

    # Basic diagnostics for silence or missing audio
    if len(audio_bytes) < 2000:
        st.warning("Recording looks empty or too short. Check mic permissions and record again.")
        st.stop()

    try:
        with wave.open(io.BytesIO(audio_bytes), "rb") as w:
            duration_sec = w.getnframes() / float(w.getframerate())
        st.caption(f"Audio duration: {duration_sec:.2f}s")
    except wave.Error:
        st.caption("Audio duration: unknown (non-WAV format)")

    st.audio("input_audio.wav")

    # ------------------------
    # 1️⃣ Speech to Text
    # ------------------------

    st.write("### 📝 Transcribing...")

    stt_url = "https://api.sarvam.ai/speech-to-text"

    with open("input_audio.wav", "rb") as audio_data:

        files = {
            "file": ("input_audio.wav", audio_data, "audio/wav")
        }

        data = {
            "language_code": source_lang
        }

        headers = {
            "api-subscription-key": API_KEY
        }

        stt_response = requests.post(
            stt_url,
            headers=headers,
            files=files,
            data=data
        )

    if stt_response.status_code != 200:
        st.error("❌ Speech-to-Text API Error")
        st.write(stt_response.text)
        st.stop()

    stt_result = stt_response.json()

    transcription = (
        stt_result.get("text")
        or stt_result.get("transcript")
        or stt_result.get("transcription")
        or ""
    )

    st.markdown('<div class="section-title">Transcription</div>', unsafe_allow_html=True)
    st.markdown("### Transcription")
    st.write(transcription)

    if transcription == "":
        st.warning("No speech detected")
        st.caption("Raw STT response for debugging:")
        st.write(stt_result)
        st.stop()

    # ------------------------
    # 2️⃣ Translation
    # ------------------------

    st.write("### Translating...")

    translate_url = "https://api.sarvam.ai/translate"

    translate_payload = {
        "input": transcription,
        "source_language_code": source_lang,
        "target_language_code": target_lang
    }

    translate_headers = {
        "api-subscription-key": API_KEY,
        "Content-Type": "application/json"
    }

    translate_response = requests.post(
        translate_url,
        headers=translate_headers,
        json=translate_payload
    )

    if translate_response.status_code != 200:
        st.error("❌ Translation API Error")
        st.write(translate_response.text)
        st.stop()

    translate_result = translate_response.json()

    translated_text = (
        translate_result.get("translated_text")
        or translate_result.get("translation")
        or ""
    )

    st.markdown('<div class="section-title">Translation</div>', unsafe_allow_html=True)
    st.markdown("### Translated Text")
    st.write(translated_text)

    if translated_text == "":
        st.warning("Translation failed")
        st.stop()

    # ------------------------
    # 3️⃣ Text to Speech
    # ------------------------

    st.write("### Generating Speech...")

    tts_url = "https://api.sarvam.ai/text-to-speech"

    tts_payload = {
        "text": translated_text,
        "language_code": target_lang,
        "speaker": speaker
    }

    tts_headers = {
        "api-subscription-key": API_KEY,
        "Content-Type": "application/json"
    }

    tts_response = requests.post(
        tts_url,
        headers=tts_headers,
        json=tts_payload
    )

    if tts_response.status_code != 200:
        st.error("❌ Text-to-Speech API Error")
        st.write(tts_response.text)
        st.stop()

    content_type = tts_response.headers.get("Content-Type", "")
    audio_bytes = None
    audio_format = None

    # Some TTS APIs return JSON with a base64 audio payload or URL.
    if "application/json" in content_type or tts_response.text.strip().startswith("{"):
        tts_json = tts_response.json()
        audio_b64 = (
            tts_json.get("audio")
            or tts_json.get("audio_base64")
            or tts_json.get("audio_content")
        )
        if not audio_b64:
            audios = tts_json.get("audios")
            if isinstance(audios, list) and len(audios) > 0:
                audio_b64 = audios[0]
        audio_url = tts_json.get("audio_url") or tts_json.get("url")

        if audio_b64:
            audio_bytes = base64.b64decode(audio_b64)
        elif audio_url:
            audio_fetch = requests.get(audio_url)
            if audio_fetch.status_code == 200:
                audio_bytes = audio_fetch.content
                audio_format = audio_fetch.headers.get("Content-Type")
        else:
            st.error("❌ TTS response missing audio payload")
            st.write(tts_json)
            st.stop()
    else:
        audio_bytes = tts_response.content
        audio_format = content_type if content_type.startswith("audio/") else None

    if not audio_bytes or len(audio_bytes) < 2000:
        st.error("❌ Empty audio from TTS")
        st.caption(f"TTS Content-Type: {content_type}")
        st.caption(f"TTS bytes: {0 if not audio_bytes else len(audio_bytes)}")
        st.stop()

    with open("translated_audio.wav", "wb") as f:
        f.write(audio_bytes)

    st.markdown('<div class="section-title">Audio</div>', unsafe_allow_html=True)
    st.markdown("### Translated Speech")
    if audio_format:
        st.audio("translated_audio.wav", format=audio_format)
    else:
        st.audio("translated_audio.wav")





