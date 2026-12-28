from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    session_id: str | None = None


class ScrapeRequest(BaseModel):
    url: str


class IngestResponse(BaseModel):
    status: str
    chunks_indexed: int
    sources: list[str]


class SourceInfo(BaseModel):
    source: str
    chunks: int
