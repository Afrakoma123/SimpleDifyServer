# main_dify_proxy.py
import httpx
from fastapi import FastAPI, HTTPException, Request, Header
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import logging
import uvicorn

# --- Import settings from config.py ---
from config import settings # Key change: Import the settings instance

# --- Logging Configuration (using imported settings) ---
# Validate LOG_LEVEL
numeric_level = getattr(logging, settings.LOG_LEVEL.upper(), None)
if not isinstance(numeric_level, int):
    logging.warning(f"Invalid log level: {settings.LOG_LEVEL}. Defaulting to INFO.")
    numeric_level = logging.INFO
logging.basicConfig(level=numeric_level, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# --- Pydantic Models for Request Body (matching Dify's structure) ---
# These remain the same as they model external API structures
class FileModel(BaseModel):
    type: str
    transfer_method: str
    url: str

class DifyChatRequest(BaseModel):
    inputs: Dict[str, Any] = Field(default_factory=dict)
    query: str
    response_mode: str
    conversation_id: Optional[str] = ""
    user: str
    files: Optional[List[FileModel]] = None

class DifyUsageMetadata(BaseModel):
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    total_tokens: Optional[int] = None
    total_price: Optional[str] = None
    latency: Optional[float] = None

class DifyRetrieverResource(BaseModel):
    position: Optional[int] = None
    dataset_id: Optional[str] = None
    dataset_name: Optional[str] = None
    document_id: Optional[str] = None
    document_name: Optional[str] = None
    segment_id: Optional[str] = None
    score: Optional[float] = None
    content: Optional[str] = None

class DifyMetadata(BaseModel):
    usage: Optional[DifyUsageMetadata] = None
    retriever_resources: Optional[List[DifyRetrieverResource]] = None

class DifyChatResponse(BaseModel):
    event: Optional[str] = None
    task_id: Optional[str] = None
    id: Optional[str] = None
    message_id: Optional[str] = None
    conversation_id: Optional[str] = None
    mode: Optional[str] = None
    answer: Optional[str] = None
    metadata: Optional[DifyMetadata] = None
    created_at: Optional[int] = None


# --- FastAPI Setup ---
app = FastAPI(
    title=settings.APP_TITLE,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
)

# --- CORS Middleware ---
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- HTTP Client ---
client = httpx.AsyncClient(base_url=str(settings.DIFY_API_BASE_URL))

@app.on_event("startup")
async def startup_event():
    logger.info("FastAPI application startup...")
    if settings.DIFY_API_KEY == "YOUR_DIFY_API_KEY_HERE" or not settings.DIFY_API_KEY:
        logger.warning("DIFY_API_KEY is not set or using placeholder. Please set it in .env or as an environment variable via config.py.")

@app.on_event("shutdown")
async def shutdown_event():
    await client.aclose()
    logger.info("FastAPI application shutdown...")

# --- API Endpoint ---
@app.post("/v1/chat-messages")
async def chat_with_dify(
    dify_request: DifyChatRequest,
    authorization: Optional[str] = Header(None)
):
    if not settings.DIFY_API_KEY or settings.DIFY_API_KEY == "YOUR_DIFY_API_KEY_HERE":
        raise HTTPException(status_code=500, detail="Dify API Key is not configured on the server.")

    headers = {
        "Authorization": f"Bearer {settings.DIFY_API_KEY}",
        "Content-Type": "application/json",
    }

    payload = dify_request.model_dump(exclude_unset=True)
    logger.info(f"Forwarding request to Dify: {payload}")

    try:
        async def stream_dify_response():
            async with client.stream("POST", "/chat-messages", headers=headers, json=payload, timeout=settings.HTTP_TIMEOUT) as response:
                if response.status_code != 200:
                    error_content = await response.aread()
                    logger.error(f"Dify API Error ({response.status_code}): {error_content.decode()}")
                    yield f'{{"event": "error", "error_code": {response.status_code}, "error_message": "{error_content.decode()}"}}\n'
                    return
                logger.info(f"Dify API responded with status: {response.status_code}")
                async for chunk in response.aiter_bytes():
                    yield chunk

        if dify_request.response_mode == "streaming":
            logger.info("Streaming response from Dify...")
            return StreamingResponse(stream_dify_response(), media_type="text/event-stream")
        else:
            logger.info("Requesting blocking response from Dify...")
            response = await client.post("/chat-messages", headers=headers, json=payload, timeout=settings.HTTP_TIMEOUT)
            response.raise_for_status()
            return response.json()

    except httpx.HTTPStatusError as e:
        logger.error(f"HTTP error forwarding request to Dify: {e.response.status_code} - {e.response.text}", exc_info=True)
        raise HTTPException(status_code=e.response.status_code, detail=f"Error from Dify API: {e.response.text}")
    except httpx.RequestError as e:
        logger.error(f"Request error forwarding to Dify: {e}", exc_info=True)
        raise HTTPException(status_code=503, detail=f"Service unavailable: Could not connect to Dify API. {e}")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"An internal server error occurred: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "ok", "message": f"{settings.APP_TITLE} is running"}

if __name__ == "__main__":
    logger.info(f"Starting Uvicorn server on {settings.APP_HOST}:{settings.APP_PORT}")
    uvicorn.run(
        "afra_server:app", # This should refer to this file and the app instance
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        log_level=settings.LOG_LEVEL.lower(),
        reload=True # Be mindful of reload in production
    )