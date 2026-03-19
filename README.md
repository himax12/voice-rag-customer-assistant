# Voice RAG Customer Care Assistant

A voice-enabled, privacy-first customer support assistant that answers questions from your **local** documentation using a **stateful Retrieval-Augmented Generation (RAG)** workflow.

- **Voice in / voice out**: real-time Speech-to-Text (STT) and Text-to-Speech (TTS)
- **Grounded answers**: retrieval over your curated Markdown knowledge base (no free-form hallucinations)
- **Conversation memory**: session-based, stateful dialogue for natural follow-ups
- **Modular agent graph**: implemented with LangGraph for clarity and extensibility
- **Decoupled architecture**: FastAPI backend + Streamlit frontend

---

## Architecture

**Client–server flow**

1. **Streamlit (Frontend)**
   - Records microphone input
   - Runs STT
   - Sends text + `session_id` to the backend
2. **FastAPI (Backend)**
   - Executes the LangGraph RAG agent
   - Retrieves relevant context from a FAISS vector store
   - Generates an answer with the LLM using retrieved docs + chat history
3. **Streamlit (Frontend)**
   - Plays the response with TTS

```
User voice
  -> Streamlit (STT)
  -> FastAPI /chat (session_id)
  -> LangGraph agent
       - Retrieve (FAISS)
       - Generate (LLM + history + docs)
  -> Streamlit (TTS)
```

---

## Tech Stack

- **Backend**: FastAPI, LangGraph, LangChain, Transformers, FAISS, Uvicorn
- **Frontend**: Streamlit, streamlit-mic-recorder, PyDub
- **Runtime**: Python 3.13+
- **Dependencies**: Poetry

---

## Repository Layout

```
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
- [Poetry](https://python-poetry.org/) installed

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

Wait for the log message indicating the agent is ready (e.g., *“Stateful RAG Agent is ready”*).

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
