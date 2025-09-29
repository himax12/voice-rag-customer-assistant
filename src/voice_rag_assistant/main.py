import logging
import uvicorn
from fastapi import FastAPI, status
from dotenv import load_dotenv
import os

# --- Basic Configuration ---
# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler() # Output logs to the console
    ]
)
logger = logging.getLogger(__name__)

# --- FastAPI App Initialization ---
app = FastAPI(
    title="Voice RAG Customer Care Assistant API",
    description="Backend services for the Voice RAG assistant.",
    version="0.1.0",
)

# --- API Endpoints ---
@app.on_event("startup")
async def startup_event():
    """Log a message when the application starts."""
    logger.info("🚀 FastAPI application has started.")

@app.get("/health", status_code=status.HTTP_200_OK, tags=["Monitoring"])
async def check_health():
    """Health check endpoint to ensure the service is running."""
    return {"status": "ok", "message": "Service is healthy"}

@app.on_event("shutdown")
async def shutdown_event():
    """Log a message when the application shuts down."""
    logger.info("🛑 FastAPI application is shutting down.")

# --- Main Execution ---
if __name__ == "__main__":
    # This block allows running the app directly with `python src/voice_rag_assistant/main.py`
    # However, for development, it's better to use `uvicorn`.
    host = os.getenv("API_HOST", "127.0.0.1")
    port = int(os.getenv("API_PORT", 8000))
    uvicorn.run(app, host=host, port=port)