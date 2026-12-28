import logging
import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()

from routers import chat, ingest  # noqa: E402  (needs env loaded first)
from routers.ingest import index_knowledge  # noqa: E402
from services import vectorstore  # noqa: E402

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(_: FastAPI):
    """
    On hosts with an ephemeral filesystem (Cloud Run), every new instance
    starts with an empty Chroma store. Index knowledge/*.md once at startup
    so the assistant can answer immediately. Scraped URLs are not restored.
    """
    if os.getenv("AUTO_INDEX_ON_STARTUP", "false").lower() == "true" and vectorstore.count() == 0:
        try:
            result = index_knowledge()
            logger.info("Startup index: %d chunks from %s", result.chunks_indexed, result.sources)
        except Exception:  # keep serving /health even if embeddings are misconfigured
            logger.exception("Startup index failed")
    yield


app = FastAPI(title="My AI Portfolio API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:3000")],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat.router)
app.include_router(ingest.router)


@app.get("/health")
def health():
    return {"status": "ok", "message": "my-ai-portfolio backend is running"}
