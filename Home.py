import streamlit as st
import requests
import uuid  # Import the uuid library to generate session IDs
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
from gtts import gTTS
import io
import base64
from pydub import AudioSegment

# --- CONFIGURATION & SESSION MANAGEMENT ---

FASTAPI_URL = "http://127.0.0.1:8000/chat" 

# Generate a unique ID for the session if it doesn't exist
if 'session_id' not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())

# --- API COMMUNICATION ---
def get_rag_response_from_api(question: str, session_id: str):
    """Sends a question and session_id to the FastAPI backend."""
    try:
        # Send the session_id in the request payload
        response = requests.post(FASTAPI_URL, json={"question": question, "session_id": session_id})
        response.raise_for_status()
        return response.json().get("answer", "Sorry, I couldn't get a valid response.")
    except requests.exceptions.RequestException as e:
        st.error(f"Could not connect to the backend: {e}")
        return "Error: Could not reach the backend service. Please ensure it is running."

# --- AUDIO & STYLING FUNCTIONS (No changes here) ---
def load_css(file_name):
    try:
        with open(file_name) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning(f"CSS file not found: {file_name}. Using default styles.")

def transcribe_audio(audio_bytes):
    if not audio_bytes: return ""
    r = sr.Recognizer()
    try:
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_bytes))
        wav_buffer = io.BytesIO()
        audio_segment.export(wav_buffer, format="wav")
        wav_buffer.seek(0)
        with sr.AudioFile(wav_buffer) as source:
            audio_data = r.record(source)
        text = r.recognize_google(audio_data)
        return text
    except Exception:
        return "Could not understand audio. Please try again."

def text_to_speech_autoplay(text):
    if not text: return ""
    try:
        tts = gTTS(text=text, lang='en')
        audio_fp = io.BytesIO()
        tts.write_to_fp(audio_fp)
        audio_fp.seek(0)
        audio_base64 = base64.b64encode(audio_fp.read()).decode('utf-8')
        audio_html = f"""<audio autoplay><source src="data:audio/mp3;base64,{audio_base64}" type="audio/mpeg"></audio>"""
        return audio_html
    except Exception as e:
        st.error(f"Error generating speech: {e}")
        return ""

# --- MAIN UI LAYOUT ---
st.set_page_config(page_title="Voice RAG Assistant", page_icon="🎙️", layout="centered")
load_css("style.css")

if 'history' not in st.session_state:
    st.session_state.history = []

st.title("🎙️ Voice RAG Customer Care Assistant")
st.write("I am an AI assistant. Ask me anything about our company policies!")

for user_msg, bot_msg in st.session_state.history:
    st.chat_message("user").write(user_msg)
    st.chat_message("assistant").write(bot_msg)

st.write("---")
audio_info = mic_recorder(start_prompt="Click to speak", stop_prompt="Click to stop", just_once=True, key='mic')

if audio_info and audio_info['bytes']:
    user_text = transcribe_audio(audio_info['bytes'])
    
    if user_text and (not st.session_state.history or st.session_state.history[-1][0] != user_text):
        st.chat_message("user").write(user_text)
        
        with st.spinner("Thinking..."):
            # Pass the session_id to the API call
            bot_response = get_rag_response_from_api(user_text, st.session_state.session_id)
        
        st.chat_message("assistant").write(bot_response)
        
        audio_player_html = text_to_speech_autoplay(bot_response)
        st.components.v1.html(audio_player_html, height=0)
        
        st.session_state.history.append((user_text, bot_response))
        # The st.rerun() call was removed from here to fix the duplicate key error.
        # Streamlit will automatically rerun the script after the mic_recorder gets a value.

