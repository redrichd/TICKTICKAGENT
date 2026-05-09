from fastapi import FastAPI, HTTPException, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import asyncio
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
import google.generativeai as genai
from ticktick_sdk import TickTickClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="TickTick AI Assistant")

# Configure Gemini
GENAI_API_KEY = os.environ.get("GEMINI_API_KEY")
if GENAI_API_KEY:
    genai.configure(api_key=GENAI_API_KEY)

class ChatRequest(BaseModel):
    prompt: str

class EmailRequest(BaseModel):
    subject: str
    content: str

@app.get("/")
async def root():
    return FileResponse("app/static/index.html")

@app.post("/api/chat")
async def chat_with_gemini(request: ChatRequest):
    if not GENAI_API_KEY:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not set in .env")
    
    try:
        # Fetch data from TickTick
        tasks_data_str = ""
        async with TickTickClient.from_settings() as client:
            completed_tasks = await client.get_completed_tasks(days=7, limit=50)
            active_tasks = await client.get_all_tasks()
            
            tasks_data_str += "=== Recently Completed Tasks (Last 7 Days) ===\n"
            for t in completed_tasks:
                tasks_data_str += f"- [{t.completed_time}] {t.title}\n"
            
            tasks_data_str += "\n=== Active Tasks ===\n"
            for t in active_tasks[:50]: # Limit to 50 to avoid huge context
                tasks_data_str += f"- {t.title} (Priority: {t.priority})\n"

        # Call Gemini
        model = genai.GenerativeModel('gemini-2.5-flash')
        system_prompt = (
            "You are an expert productivity assistant. You have access to the user's TickTick data. "
            "Analyze the data and answer the user's prompt. Format your response in clean Markdown. "
            "Focus on actionable insights, MECE principles, and clear organization."
        )
        
        full_prompt = f"{system_prompt}\n\nUser TickTick Data Context:\n{tasks_data_str}\n\nUser Request: {request.prompt}"
        
        response = model.generate_content(full_prompt)
        return {"response": response.text}

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/send_email")
async def send_to_ticktick(request: EmailRequest):
    smtp_server = os.environ.get("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.environ.get("SMTP_PORT", 587))
    smtp_user = os.environ.get("SMTP_USER")
    smtp_pass = os.environ.get("SMTP_PASS")
    ticktick_email = os.environ.get("TICKTICK_MAIL_TO_ADDRESS")

    if not all([smtp_user, smtp_pass, ticktick_email]):
        raise HTTPException(status_code=500, detail="SMTP credentials or TickTick email address are missing in .env")

    try:
        msg = MIMEMultipart()
        msg['From'] = smtp_user
        msg['To'] = ticktick_email
        msg['Subject'] = Header(request.subject, 'utf-8').encode()
        
        # Send as plain text with utf-8 encoding
        msg.attach(MIMEText(request.content, 'plain', 'utf-8'))
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
        server.quit()
        
        return {"status": "success", "message": "Successfully sent to TickTick."}
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# Mount static files
app.mount("/static", StaticFiles(directory="app/static"), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
