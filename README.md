Voice RAG Customer Care Assistant
This project is a sophisticated, voice-enabled AI customer care assistant. It uses a stateful, graph-based Retrieval-Augmented Generation (RAG) pipeline to provide accurate, context-aware answers from a local knowledge base. The application features a decoupled architecture with a FastAPI backend for AI processing and a Streamlit frontend for user interaction.

✨ Key Features
Real-Time Voice Interface: Users can ask questions naturally by speaking, with real-time Speech-to-Text (STT) and Text-to-Speech (TTS) capabilities.

Stateful Conversations: The assistant remembers the context of the conversation, allowing for natural follow-up questions.

Retrieval-Augmented Generation (RAG): The AI answers questions based on a secure, local set of documents, ensuring responses are factual and grounded in your provided information. It will not hallucinate answers.

Modular Graph-Based AI: The core logic is built with LangGraph, creating a modular and extensible agent that is easy to debug and upgrade.

Decoupled Architecture: A robust FastAPI backend handles all AI processing, while a lightweight Streamlit frontend manages the user interface, creating a scalable and maintainable system.

Local & Private: The entire pipeline, including the Large Language Model (google/flan-t5-large), runs locally, ensuring data privacy.

🏗️ Architecture Overview
The application follows a client-server model. The user interacts with the Streamlit frontend, which captures their voice, sends the transcribed text to the backend, and plays the audio response. The FastAPI backend manages the stateful RAG agent built with LangGraph.

Data Flow:

User Voice 🎤
┃
┣━━> 1. Streamlit Frontend (Speech-to-Text)
┃
┣━━> 2. FastAPI Backend (/chat endpoint with session_id)
┃
┣━━> 3. LangGraph Agent Execution
┃ ┃
┃ ┣━━> 3a. Retrieve Node (Finds relevant docs from FAISS Vector Store)
┃ ┃
┃ ┗━━> 3b. Generate Node (LLM creates an answer using docs & chat history)
┃
┣━━> 4. FastAPI sends response back to Streamlit
┃
┗━━> 5. Streamlit Frontend (Text-to-Speech) 🔊

🛠️ Tech Stack
Backend: FastAPI, LangGraph, LangChain, Transformers, FAISS, Uvicorn

Frontend: Streamlit, Streamlit-Mic-Recorder, PyDub

Core: Python 3.13+, Poetry for dependency management

🚀 Getting Started

1. Project Structure
   voice-rag-assistant/
   ├── .streamlit/
   │ └── config.toml # Streamlit theme configuration
   ├── knowledge_base/ # Your markdown documents go here
   ├── src/
   │ └── voice_rag_assistant/
   │ ├── **init**.py
   │ ├── main.py # FastAPI server logic
   │ ├── rag_graph.py # Stateful LangGraph agent
   │ └── rag_pipeline.py # RAG building blocks (models, prompts)
   ├── .gitignore
   ├── Home.py # Streamlit frontend application
   ├── poetry.lock
   ├── pyproject.toml # Project dependencies
   ├── README.md # This file
   └── style.css # Custom CSS for the frontend

2. Installation
   First, ensure you have Python 3.13+ and Poetry installed.

# 1. Clone this repository

git clone <your-repo-url>
cd voice-rag-assistant

# 2. Install all project dependencies

poetry install

3. Populate Knowledge Base
   Add your custom .md documentation files into the knowledge_base/ directory. The RAG agent will automatically load and process them on startup.

4. How to Run
   The application requires two separate terminals to run the backend and frontend simultaneously.

Terminal 1: Start the Backend

poetry run start-backend

Wait for the log message ✅ Stateful RAG Agent is ready. before proceeding.

Terminal 2: Start the Frontend

poetry run streamlit run Home.py

The application will open in your web browser, ready to use.
