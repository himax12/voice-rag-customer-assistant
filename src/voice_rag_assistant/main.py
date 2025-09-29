# src/voice_rag_assistant/main.py

import sys
import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from contextlib import asynccontextmanager
from typing import List
from langchain_core.messages import HumanMessage, AIMessage

# Add src to path to solve import issues
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir, os.pardir))
src_path = os.path.join(project_root, 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

# Import the new agent setup function
from voice_rag_assistant.rag_graph import setup_stateful_rag

# --- Pydantic Models ---
class ChatRequest(BaseModel):
    question: str
    session_id: str

class ChatResponse(BaseModel):
    answer: str

# --- App State ---
app_state = {}
# In-memory store for conversation histories. In production, use a database.
conversations = {}

# --- Lifespan Management ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Application startup: Loading Stateful RAG Agent...")
    app_state["rag_agent"] = setup_stateful_rag()
    print("✅ Stateful RAG Agent is ready.")
    yield
    app_state.clear()
    conversations.clear()
    print("🛑 Application shutdown.")

# --- FastAPI App Initialization ---
app = FastAPI(title="Stateful Voice RAG Assistant API", lifespan=lifespan)

# --- API Endpoints ---
@app.post("/chat", response_model=ChatResponse)
async def handle_chat(request: ChatRequest):
    agent = app_state.get("rag_agent")
    if not agent:
        raise HTTPException(status_code=503, detail="RAG agent is not ready.")

    # Get or create conversation history
    session_id = request.session_id
    if session_id not in conversations:
        conversations[session_id] = []
    
    chat_history = conversations[session_id]

    # Invoke the stateful agent with the current state
    result_state = agent.invoke({
        "question": request.question,
        "chat_history": chat_history
    })
    
    answer = result_state.get("generation", "Sorry, I encountered an error.")

    # Update the history with the new exchange
    conversations[session_id].append(HumanMessage(content=request.question))
    conversations[session_id].append(AIMessage(content=answer))

    return ChatResponse(answer=answer)