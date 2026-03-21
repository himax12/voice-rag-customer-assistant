# Start the FastAPI backend
# Run from the project root directory
Write-Host "🚀 Starting Voice RAG Backend (FastAPI on http://127.0.0.1:8000)..." -ForegroundColor Cyan
uv run uvicorn voice_rag_assistant.main:app --app-dir src --host 127.0.0.1 --port 8000 --reload
