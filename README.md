# Voice RAG Customer Care Assistant

A voice-enabled, privacy-first customer support assistant that answers questions from your **local** documentation using a **stateful Retrieval-Augmented Generation (RAG)** workflow.

- **Voice in / voice out**: real-time Speech-to-Text (STT) and Text-to-Speech (TTS)
- **Grounded answers**: retrieval over your curated Markdown knowledge base (no free-form hallucinations)
- **Conversation memory**: session-based, stateful dialogue for natural follow-ups
- **Modular agent graph**: implemented with LangGraph for clarity and extensibility
- **Decoupled architecture**: FastAPI backend + Streamlit frontend

---

## Architecture

```mermaid
sequenceDiagram
  autonumber
  actor U as User
  participant ST as Streamlit Frontend
  participant API as FastAPI Backend
  participant LG as LangGraph Agent
  participant VS as FAISS Vector Store
  participant LLM as Local LLM

  U->>ST: Speak question (audio)
  ST->>ST: Speech-to-Text (STT)
  ST->>API: POST /chat (text, session_id)

  API->>LG: Run agent (state + user message)
  LG->>VS: Similarity search (retrieve relevant docs)
  VS-->>LG: Top-k documents / chunks
  LG->>LLM: Generate answer (docs + chat history + question)
  LLM-->>LG: Answer text

  LG-->>API: Return answer + updated state
  API-->>ST: Response (answer text)
  ST->>ST: Text-to-Speech (TTS)
  ST-->>U: Play response (audio)
```

---

## Tech Stack

- **Backend**: FastAPI, LangGraph, LangChain, Transformers, FAISS, Uvicorn
- **Frontend**: Streamlit, streamlit-mic-recorder, PyDub
- **Runtime**: Python 3.13+
- **Dependencies**: Poetry

---

## Repository Layout

```text
.
├── .streamlit/            # Streamlit theme configuration
├── knowledge_base/        # Your Markdown documents (.md)
├── src/voice_rag_assistant/
│   ├── __init__.py
│   ├── main.py            # FastAPI server
│   ├── rag_graph.py       # Stateful LangGraph agent
│   └── rag_pipeline.py    # RAG building blocks (models, prompts)
├── Home.py                # Streamlit app
├── style.css              # Custom frontend styling
├── pyproject.toml
└── README.md
```

---

## Getting Started

### Prerequisites

- Python **3.13+**
- Poetry installed

### Installation

```bash
git clone https://github.com/himax12/voice-rag-customer-assistant.git
cd voice-rag-customer-assistant
poetry install
```

### Add your knowledge base

Place your `.md` files in `knowledge_base/`. The RAG pipeline loads and indexes these documents on startup.

### Run the app

You’ll run backend and frontend in separate terminals.

**Terminal 1 — Backend**

```bash
poetry run start-backend
```

Wait for the log message indicating the agent is ready (e.g., “Stateful RAG Agent is ready”).

**Terminal 2 — Frontend**

```bash
poetry run streamlit run Home.py
```

Open the printed Streamlit URL in your browser and start asking questions by voice.

---

## Configuration

Copy the example env file and update values as needed:

```bash
cp .env.example .env
```

---

## Notes

- For best retrieval quality, keep knowledge base documents concise and well-structured.
- If you change documents in `knowledge_base/`, restart the backend to rebuild the index.