import streamlit as st
import google.generativeai as genai
from gtts import gTTS
import tempfile
import os

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="AI Interview Bot - IIT Dhanbad", page_icon="🎙️")
st.title("🎙️ AI Voice Bot Assessment")
st.markdown("### Instructions:")
st.markdown("1. Record your question.\n2. Click **'Ask Bot'**.")

# --- 1. SETUP API KEY (The Fixed Part) ---
# We try to get the key from secrets (for the Cloud). 
# If it fails, we ask for it in the sidebar (for your Laptop).
api_key = None

try:
    # This tries to fetch the key from the cloud's secure storage
    if "GOOGLE_API_KEY" in st.secrets:
        api_key = st.secrets["GOOGLE_API_KEY"]
except Exception:
    # If the secure storage isn't found (like on your laptop), it ignores the error
    pass

# If no key was found in secrets, show the sidebar input
if not api_key:
    api_key = st.sidebar.text_input("Enter Google Gemini API Key", type="password")

if not api_key:
    st.warning("⚠️ Please enter your API Key to start.")
    st.stop()

genai.configure(api_key=api_key)

# --- 2. PERSONA CONFIGURATION ---
SYSTEM_PROMPT = """
your are a person who know all infromation of world 

TASK:
- You will receive an AUDIO file input.
- Listen to the question in the audio.
- Answer the question confidently and professionally.
- Keep answers concise (2-3 sentences max).
"""

# --- 3. FUNCTIONS ---

def get_gemini_audio_response(audio_path):
    # We use Gemini 2.5 Flash which can "hear" audio natively
    model = genai.GenerativeModel('gemini-2.5-flash', system_instruction=SYSTEM_PROMPT)
    
    # Upload the audio file to Gemini
    myfile = genai.upload_file(audio_path, mime_type="audio/wav")
    
    # Ask it to answer
    response = model.generate_content([myfile, "Listen to this audio and answer the question inside it."])
    return response.text

def text_to_speech_file(text):
    tts = gTTS(text=text, lang='en')
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        tts.save(fp.name)
        return fp.name

# --- 4. MAIN APP ---

audio_value = st.audio_input("Record your voice")

if st.button("Ask Bot"):
    if audio_value:
        with st.spinner("Listening & Thinking..."):
            try:
                # 1. Save Audio to Temp File
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_audio:
                    tmp_audio.write(audio_value.read())
                    tmp_audio_path = tmp_audio.name
                
                # 2. Send Audio DIRECTLY to Gemini
                ai_response_text = get_gemini_audio_response(tmp_audio_path)
                st.success(f"Bot: {ai_response_text}")

                # 3. Speak the Answer
                audio_file_path = text_to_speech_file(ai_response_text)
                st.audio(audio_file_path, format="audio/mp3", autoplay=True)
                
            except Exception as e:
                st.error(f"Error: {e}")
    else:
        st.warning("Please record something first!")