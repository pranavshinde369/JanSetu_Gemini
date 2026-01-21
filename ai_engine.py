import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Load API Keys
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# 1. Load the Government Schemes Database
try:
    with open("schemes.json", "r", encoding="utf-8") as f:
        SCHEME_DB = json.load(f)["schemes"]
except FileNotFoundError:
    print("ERROR: schemes.json not found!")
    SCHEME_DB = []

def transcribe_audio(file_path):
    """
    Simulated for now since Whisper is paid.
    For Hackathon demo, we can use a free library or mock it.
    """
    # OPTION A: Use 'speech_recognition' library (Free, uses Google Speech API)
    # pip install SpeechRecognition pydub
    
    # For now, to keep your code running without errors, we will mock it 
    # or you can install the free library. Let's return a placeholder if library missing.
    return "User voice input placeholder"

def get_ai_response(user_text, conversation_history=[]):
    """
    Step 2: The 'Brain' (Powered by Google Gemini Free Tier)
    """

    # Use the 'gemini-2.0-flash' model (Fast & Free)
    model = genai.GenerativeModel('gemini-2.0-flash')

    system_prompt = f"""
    You are 'JanSetu', an empathetic AI government caseworker.
    
    YOUR KNOWLEDGE BASE (JSON):
    {json.dumps(SCHEME_DB)}

    INSTRUCTIONS:
    1. **Language:** DETECT the user's language and REPLY IN THE EXACT SAME LANGUAGE/DIALECT.
    2. **Empathy:** Be kind.
    3. **Logic Flow:**
       - **Identify:** Search Knowledge Base for a matching scheme based on: "{user_text}".
       - **Check:** Do we have ALL 'required_details'?
       - **Ask:** If missing, ask for ONE detail.
       - **Finalize:** If all present, output JSON format.

    CRITICAL: If (and ONLY if) you have ALL details, output strictly JSON:
    {{
        "action": "GENERATE_PDF",
        "scheme_name": "Scheme Name",
        "user_data": {{ "field": "value" }},
        "reply_text": "Generating form..."
    }}
    """

    # Build the chat history for Gemini
    chat = model.start_chat(history=[])
    
    # Send the system prompt + user text
    # Gemini handles context differently, but for a simple query:
    response = chat.send_message(system_prompt + "\n\nUSER SAYS: " + user_text)
    
    return response.text

def text_to_speech(text, output_file="response.mp3"):
    """
    Free Alternative: gTTS (Google Text-to-Speech)
    RUN: pip install gTTS
    """
    from gtts import gTTS
    try:
        # Detect language logic can be added here, defaulting to Hindi/English mix
        tts = gTTS(text, lang='hi') 
        tts.save(output_file)
        return output_file
    except Exception as e:
        print(f"Error in TTS: {e}")
        return None