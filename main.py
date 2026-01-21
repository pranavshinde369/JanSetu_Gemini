from fastapi import FastAPI, Form, BackgroundTasks, Request
from fastapi.staticfiles import StaticFiles
from twilio.rest import Client
from twilio.twiml.messaging_response import MessagingResponse
import os
import json
import requests
import re
from dotenv import load_dotenv

# Import our modules
from ai_engine import transcribe_audio, get_ai_response, text_to_speech
from pdf_generator import generate_filled_pdf

load_dotenv()
app = FastAPI()

# 1. MOUNT STATIC FOLDERS (Crucial for WhatsApp)
if not os.path.exists("filled_forms"):
    os.makedirs("filled_forms")
if not os.path.exists("temp_audio"):
    os.makedirs("temp_audio")

app.mount("/downloads", StaticFiles(directory="filled_forms"), name="downloads")
app.mount("/audio", StaticFiles(directory="temp_audio"), name="audio")

# Twilio Setup
TWILIO_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH = os.getenv("TWILIO_AUTH_TOKEN")
client = Client(TWILIO_SID, TWILIO_AUTH)

# Simple Memory
user_sessions = {}

def process_whatsapp_audio(sender_id, media_url, host_url):
    print(f"--- Processing Message from {sender_id} ---")
    
    try:
        # 1. Download User's Audio
        r = requests.get(media_url, auth=(TWILIO_SID, TWILIO_AUTH))
        clean_id = sender_id.replace('whatsapp:','').replace('+','')
        input_file = f"temp_audio/{clean_id}_input.ogg"
            
        with open(input_file, 'wb') as f:
            f.write(r.content)
            
        # 2. Transcribe (Ears)
        user_text = transcribe_audio(input_file)
        print(f"👤 User Said: {user_text}")

        # 3. Get AI Reply (Brain)
        history = user_sessions.get(sender_id, [])
        ai_raw_response = get_ai_response(user_text, history)
        
        # 4. Check for ACTION (The "Hands")
        reply_text = ai_raw_response # Default to raw text
        pdf_url = None
        
        # Check if AI wants to generate a PDF (looks for JSON)
        if "GENERATE_PDF" in ai_raw_response:
            print("🚀 ACTION DETECTED: GENERATING PDF")
            try:
                json_match = re.search(r'\{.*\}', ai_raw_response, re.DOTALL)
                if json_match:
                    data = json.loads(json_match.group())
                    
                    # Generate the PDF
                    scheme_name = data.get("scheme_name", "Application")
                    user_data = data.get("user_data", {})
                    pdf_path = generate_filled_pdf(scheme_name, user_data)
                    
                    # Extract the friendly text to speak
                    reply_text = data.get("reply_text", "Your form is ready.")
                    
                    # Create the Download Link
                    filename = os.path.basename(pdf_path)
                    
                    # FORCE HTTPS (Crucial for Twilio)
                    clean_host = host_url.replace("http://", "https://")
                    pdf_url = f"{clean_host}/downloads/{filename}"
                    print(f"✅ Safe PDF Link: {pdf_url}")
            except Exception as e:
                print(f"⚠️ JSON Parse Error: {e}")
        
        # 5. Convert Reply to Audio (Mouth)
        clean_text_for_audio = reply_text.replace("*", "").replace("#", "")
        output_audio_filename = f"reply_{clean_id}.mp3"
        output_audio_path = f"temp_audio/{output_audio_filename}"
        
        text_to_speech(clean_text_for_audio, output_audio_path)
        
        # 6. SEND TO WHATSAPP (Split Strategy)
        
        # Step A: Send Voice Note
        clean_host = host_url.replace("http://", "https://")
        audio_link = f"{clean_host}/audio/{output_audio_filename}"
        
        try:
            client.messages.create(
                from_='whatsapp:+14155238886',
                to=sender_id,
                body=f"🗣️ (Voice Reply)", # Body text is required
                media_url=[audio_link]
            )
            print("✅ Voice Note Sent")
        except Exception as e:
            print(f"❌ Audio Failed: {e}")
            # Fallback: Send text if audio fails
            client.messages.create(
                from_='whatsapp:+14155238886',
                to=sender_id,
                body=f"🗣️ {clean_text_for_audio}"
            )

        # Step B: Send PDF (if exists)
        if pdf_url:
            try:
                client.messages.create(
                    from_='whatsapp:+14155238886',
                    to=sender_id,
                    body="📄 Here is your filled application form!",
                    media_url=[pdf_url]
                )
                print("✅ PDF Sent")
            except Exception as e:
                print(f"❌ PDF Failed: {e}")

        # Update History
        history.append({"role": "user", "content": user_text})
        history.append({"role": "model", "content": clean_text_for_audio})
        user_sessions[sender_id] = history

    except Exception as e:
        print(f"❌ Critical Error: {e}")

@app.post("/whatsapp")
async def whatsapp_webhook(request: Request, From: str = Form(...), MediaUrl0: str = Form(None), Body: str = Form(None), background_tasks: BackgroundTasks = None):
    """ Entry point """
    base_url = str(request.base_url).rstrip("/")
    resp = MessagingResponse()
    
    if MediaUrl0:
        # Send empty ack first, process in background
        resp.message("") 
        background_tasks.add_task(process_whatsapp_audio, From, MediaUrl0, base_url)
    else:
        resp.message("Please send a Voice Note! (Bol kar bataiye)")

    return str(resp)