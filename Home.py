import streamlit as st
from streamlit_mic_recorder import mic_recorder
import speech_recognition as sr
from gtts import gTTS
import io
import base64
from pydub import AudioSegment # Import pydub

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Voice RAG Assistant",
    page_icon="🎙️",
    layout="centered"
)

# --- STATE MANAGEMENT ---
if 'history' not in st.session_state:
    st.session_state.history = []
if 'user_text' not in st.session_state:
    st.session_state.user_text = ""

# --- CORE FUNCTIONS ---

def transcribe_audio(audio_bytes):
    """
    Transcribes audio bytes into text using Google's speech recognition.
    This function now includes an audio conversion step using pydub.
    """
    if not audio_bytes:
        return ""
    
    r = sr.Recognizer()
    try:
        # --- NEW CONVERSION STEP ---
        # 1. Load the audio data from bytes
        audio_segment = AudioSegment.from_file(io.BytesIO(audio_bytes))
        
        # 2. Export the audio to WAV format in memory
        wav_buffer = io.BytesIO()
        audio_segment.export(wav_buffer, format="wav")
        wav_buffer.seek(0)
        # --- END OF CONVERSION STEP ---

        # Use the converted WAV data with SpeechRecognition
        with sr.AudioFile(wav_buffer) as source:
            audio_data = r.record(source)
            
        text = r.recognize_google(audio_data)
        return text
    except sr.UnknownValueError:
        return "Could not understand audio. Please try again."
    except sr.RequestError as e:
        return f"API Error: {e}"
    except Exception as e:
        st.error(f"An unexpected error occurred during transcription: {e}")
        return ""

def text_to_speech_autoplay(text):
    """
    Converts text to speech and returns an HTML audio player that autoplays.
    """
    if not text:
        return ""
        
    tts = gTTS(text=text, lang='en')
    audio_fp = io.BytesIO()
    tts.write_to_fp(audio_fp)
    audio_fp.seek(0)
    
    audio_base64 = base64.b64encode(audio_fp.read()).decode('utf-8')
    
    audio_html = f"""
        <audio autoplay>
            <source src="data:audio/mp3;base64,{audio_base64}" type="audio/mpeg">
        </audio>
    """
    return audio_html

# --- UI LAYOUT ---
st.title("🎙️ Voice RAG Customer Care Assistant")

st.write(
    "Welcome! Press the microphone to start speaking. I'll transcribe your words and provide a spoken response."
)

# Display conversation history
for user_msg, bot_msg in st.session_state.history:
    st.chat_message("user").write(user_msg)
    st.chat_message("assistant").write(bot_msg)

# Microphone recorder widget
st.write("---")
st.write("**Start Speaking:**")
audio_info = mic_recorder(
    start_prompt="Click to speak",
    stop_prompt="Click to stop",
    just_once=True,

    key='mic'
)

# Process the recorded audio
if audio_info and audio_info['bytes']:
    st.session_state.user_text = transcribe_audio(audio_info['bytes'])
    
    if st.session_state.user_text:
        st.chat_message("user").write(st.session_state.user_text)
        
        # --- PLACEHOLDER RESPONSE ---
        bot_response = f"I heard you say: '{st.session_state.user_text}'. I am still learning how to respond intelligently."
        
        st.chat_message("assistant").write(bot_response)
        
        audio_player_html = text_to_speech_autoplay(bot_response)
        st.components.v1.html(audio_player_html, height=0)
        
        st.session_state.history.append((st.session_state.user_text, bot_response))
        st.rerun()