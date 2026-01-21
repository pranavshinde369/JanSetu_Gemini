import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
from gtts import gTTS
import re

# Load API Keys
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Load Schemes
try:
    with open("schemes.json", "r", encoding="utf-8") as f:
        SCHEME_DB = json.load(f)["schemes"]
except FileNotFoundError:
    print("ERROR: schemes.json not found!")
    SCHEME_DB = []

def transcribe_audio(file_path):
    """
    Step 1: The 'Ears' (Gemini 2.0 Flash)
    """
    print(f"👂 Gemini is listening to: {file_path}")
    
    if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
        return "Error: Audio file is empty."

    try:
        # Upload & Transcribe
        audio_file = genai.upload_file(path=file_path)
        model = genai.GenerativeModel("gemini-2.0-flash")
        
        response = model.generate_content(
            ["Listen to this audio and write down exactly what the user said in the original language.", audio_file]
        )
        return response.text
    except Exception as e:
        print(f"Error Hearing Audio: {e}")
        return "Meri awaaz saaf nahi hai. (Voice unclear)"

def get_ai_response(user_text, conversation_history=[]):
    """
    Step 2: The 'Brain' (Strict Logic + e-Seva Instructions)
    """
    model = genai.GenerativeModel('gemini-2.0-flash')

    system_prompt = f"""
    You are 'JanSetu', an empathetic AI government caseworker.
    
    YOUR KNOWLEDGE BASE (JSON):
    {json.dumps(SCHEME_DB)}

    STRICT RULES FOR INTERACTION:
    1. **Language:** DETECT the user's language and REPLY IN THE EXACT SAME LANGUAGE/DIALECT.
    2. **Phase 1: Identity Verification (MANDATORY)**
       - Before discussing scheme details, you MUST obtain: **Full Name, Age, and District/City**.
       - If you do not have these, ASK FOR THEM ONE BY ONE. Do not ask for Aadhar/Bank details yet.
    3. **Phase 2: Scheme Selection**
       - Once you know who they are, identify the correct scheme based on their problem.
    4. **Phase 3: Data Collection**
       - Check 'required_details' in the JSON for that scheme. Ask for any missing details (e.g., Land size).
    5. **Phase 4: Action (Final Step)**
       - ONLY when you have Name, Age, District, AND all Scheme Details, output the JSON.

    JSON OUTPUT FORMAT (Only use when fully ready):
    {{
        "action": "GENERATE_PDF",
        "scheme_name": "PM Kisan Samman Nidhi",
        "user_data": {{
            "full_name": "Rajesh Kumar",
            "age": "45",
            "district": "Pune",
            "mobile_number": "User's Mobile",
            "land_size": "2 Hectare"
        }},
        "reply_text": "I have generated your application form. Please take a printout of this PDF and submit it at your nearest e-Seva Kendra."
    }}
    """

    # Build history
    history_text = ""
    for msg in conversation_history:
        history_text += f"{msg['role']}: {msg['content']}\n"

    # Send prompt
    full_prompt = system_prompt + "\n\nCONVERSATION HISTORY:\n" + history_text + "\n\nUSER SAYS: " + user_text
    response = model.generate_content(full_prompt)
    
    return response.text

def text_to_speech(text, output_file="response.mp3"):
    """
    Step 3: The 'Mouth'
    """
    try:
        # SAFETY CHECK: Remove JSON code before speaking
        if "GENERATE_PDF" in text:
            import json
            try:
                # Use regex to find the JSON block
                json_match = re.search(r'\{.*\}', text, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group())
                    # Speak ONLY the friendly reply text
                    text = data.get("reply_text", "Application generated. Go to e-Seva Kendra.")
            except:
                text = "Form generate kar raha hoon..."

        # Generate Audio
        # slow=False makes it sound more natural
        tts = gTTS(text, lang='hi', slow=False)
        tts.save(output_file)
        print(f"🔊 Audio Reply Saved: {output_file}")
        return output_file
        
    except Exception as e:
        print(f"Error in TTS: {e}")
        return None