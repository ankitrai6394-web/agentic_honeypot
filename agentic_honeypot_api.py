# agentic_honeypot_api.py

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel
import re

# -------------------------
# Configuration
# -------------------------
API_KEY = "YOUR_SECURE_KEY"  # Replace with the key provided for the hackathon

# -------------------------
# Scam Detection Module
# -------------------------
SCAM_KEYWORDS = [
    "lottery", "winner", "urgent", "bank transfer", "upi", "prize", "click here"
]

def is_scam(message: str) -> bool:
    message_lower = message.lower()
    return any(keyword in message_lower for keyword in SCAM_KEYWORDS)

# -------------------------
# Entity Extraction Module
# -------------------------
def extract_entities(message: str) -> dict:
    return {
        "upi_ids": re.findall(r"[a-zA-Z0-9.\-_]{2,}@[a-zA-Z]{2,}", message),
        "bank_accounts": re.findall(r"\b\d{9,18}\b", message),
        "phishing_links": re.findall(r"https?://[^\s]+", message)
    }

# -------------------------
# Agent Conversation Module
# -------------------------
class HoneyPotAgent:
    def __init__(self):
        self.conversation_log = []

    def respond(self, scam_message: str) -> str:
        self.conversation_log.append({"scammer": scam_message})
        response = "Oh! That sounds interesting, can you explain more?"
        self.conversation_log.append({"agent": response})
        return response

# -------------------------
# Global agent instance
# -------------------------
agent = HoneyPotAgent()

# -------------------------
# FastAPI Setup
# -------------------------
app = FastAPI(title="Agentic Honey-Pot API")

class MessageRequest(BaseModel):
    message: str

# -------------------------
# Endpoint: /scam-check
# -------------------------
@app.post("/scam-check")
def scam_check(request: MessageRequest, x_api_key: str = Header(...)):
    # -------- API Key Validation --------
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")

    # -------- Input Validation --------
    scam_message = request.message
    if not isinstance(scam_message, str) or len(scam_message.strip()) == 0:
        raise HTTPException(status_code=400, detail="Invalid message input")

    # -------- Scam Detection --------
    scam_result = is_scam(scam_message)
    entities = extract_entities(scam_message)

    # -------- Agent Response --------
    if scam_result:
        agent_response = agent.respond(scam_message)
        conversation_log = agent.conversation_log
    else:
        agent_response = "No scam detected. No engagement necessary."
        conversation_log = []

    # -------- Construct Response --------
    response = {
        "input_message": scam_message,
        "is_scam": scam_result,
        "entities": entities,
        "agent_response": agent_response,
        "conversation_log": conversation_log
    }

    return response
