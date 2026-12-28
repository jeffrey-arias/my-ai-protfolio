import os

from fastapi import APIRouter, Header, HTTPException

from models.schemas import IngestResponse, ScrapeRequest, SourceInfo
from services.embeddings import embed_texts
from services.parser import parse_all_knowledge
from services.scraper import scrape_url
from services.vectorstore import add_chunks, delete_source, list_sources

router = APIRouter(prefix="/api/ingest", tags=["ingest"])


def _require_admin(x_admin_password: str | None) -> None:
    expected = os.getenv("ADMIN_PASSWORD")
    if not expected or x_admin_password != expected:
        raise HTTPException(status_code=401, detail="Invalid admin credentials")


def _embed_and_store(chunks: list[dict]) -> None:
    embeddings = embed_texts([c["text"] for c in chunks])
    for chunk, embedding in zip(chunks, embeddings):
        chunk["embedding"] = embedding
    add_chunks(chunks)


def index_knowledge() -> IngestResponse:
    """
    Re-parses every .md file in knowledge/ and (re)indexes it into Chroma.
    """
    chunks = parse_all_knowledge()
    if not chunks:
        return IngestResponse(status="ok", chunks_indexed=0, sources=[])

    sources = sorted({c["source"] for c in chunks})
    # Chunk ids are positional, so a file that shrank would leave stale
    # trailing chunks behind if we only upserted. Clear each file first.
    for source in sources:
        delete_source(source)
    _embed_and_store(chunks)
    return IngestResponse(status="ok", chunks_indexed=len(chunks), sources=sources)


@router.post("/knowledge", response_model=IngestResponse)
def ingest_knowledge(x_admin_password: str | None = Header(default=None)):
    _require_admin(x_admin_password)
    return index_knowledge()


@router.post("/url", response_model=IngestResponse)
def ingest_url(payload: ScrapeRequest, x_admin_password: str | None = Header(default=None)):
    """
    Scrapes a URL (e.g. a portfolio project page) and indexes it, replacing
    any chunks previously indexed from the same URL.
    """
    _require_admin(x_admin_password)
    delete_source(payload.url)
    chunks = scrape_url(payload.url)
    if not chunks:
        return IngestResponse(status="ok", chunks_indexed=0, sources=[])

    _embed_and_store(chunks)
    return IngestResponse(status="ok", chunks_indexed=len(chunks), sources=[payload.url])


@router.get("/sources", response_model=list[SourceInfo])
def list_indexed_sources(x_admin_password: str | None = Header(default=None)):
    _require_admin(x_admin_password)
    return list_sources()


@router.delete("/sources/{source:path}")
def remove_source(source: str, x_admin_password: str | None = Header(default=None)):
    _require_admin(x_admin_password)
    delete_source(source)
    return {"status": "ok"}
