import os
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
import uuid  # Used for generating safe, random filenames

# Ensure folders exist
if not os.path.exists("filled_forms"):
    os.makedirs("filled_forms")

def generate_filled_pdf(scheme_name, user_data):
    """
    Generates a PDF application form dynamically.
    It automatically lists ALL details provided in 'user_data'.
    """
    
    # 1. Create a SAFE Filename (Critical for Twilio)
    # We use a random ID (e.g., 'form_a1b2c3d4.pdf') so weird characters don't break the link.
    unique_id = str(uuid.uuid4())[:8]
    output_filename = f"filled_forms/form_{unique_id}.pdf"
    
    c = canvas.Canvas(output_filename, pagesize=A4)
    
    # --- HEADER ---
    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, 800, "GOVERNMENT OF INDIA")
    c.setFont("Helvetica-Bold", 14)
    c.drawString(50, 780, f"Application for: {scheme_name.upper()}")
    c.setLineWidth(2)
    c.line(50, 770, 550, 770)
    
    # --- DYNAMIC DATA FILLING ---
    # This loop writes WHATEVER data the AI collected.
    # It handles Name, Age, District, plus any extra fields like 'Land Size'.
    
    c.setFont("Helvetica", 12)
    y_pos = 730  # Start writing from here
    
    # 1. Define Priority Fields (We want these at the top)
    priority_order = ["full_name", "age", "gender", "district", "mobile_number"]
    
    # Print Priority Fields First
    for key in priority_order:
        if key in user_data:
            value = user_data.pop(key) # Get value and remove from list
            label = key.replace("_", " ").title() # Convert "full_name" -> "Full Name"
            
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y_pos, f"{label}:")
            c.setFont("Helvetica", 12)
            c.drawString(200, y_pos, str(value))
            y_pos -= 30 # Move down for next line

    # Print Any Remaining Fields (e.g., Land Size, Income, Ration Card)
    for key, value in user_data.items():
        if key not in ["scheme_name", "action"]: # Skip internal keys
            label = key.replace("_", " ").title()
            
            c.setFont("Helvetica-Bold", 12)
            c.drawString(50, y_pos, f"{label}:")
            c.setFont("Helvetica", 12)
            c.drawString(200, y_pos, str(value))
            y_pos -= 30

    # --- FOOTER & STAMP ---
    # Add a visual "Verified" stamp at the bottom
    c.setStrokeColorRGB(0, 0.5, 0) # Dark Green
    c.setLineWidth(3)
    c.rect(350, 100, 150, 50, fill=0) # Draw Box
    
    c.setFillColorRGB(0, 0.5, 0)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(365, 125, "VERIFIED BY AI")
    c.setFont("Helvetica", 10)
    c.drawString(375, 110, "JanSetu Digital Seva")

    c.save()
    print(f"🎉 PDF Generated Successfully: {output_filename}")
    return output_filename

# --- TEST BLOCK ---
if __name__ == "__main__":
    # You can run 'python pdf_generator.py' to test this file alone
    print("Testing PDF Generator...")
    
    dummy_data = {
        "full_name": "Rohan Das",
        "age": "32",
        "district": "Mumbai",
        "mobile_number": "9988776655",
        "land_size_hectare": "2.5",  # Extra field test
        "annual_income": "45000"       # Extra field test
    }
    
    path = generate_filled_pdf("PM Kisan Samman Nidhi", dummy_data)
    print(f"Check file at: {path}")