from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    # Hard cap on payload size; the guard applies a stricter limit with a strike.
    message: str = Field(max_length=4000)
    session_id: str | None = Field(default=None, max_length=100)


class ScrapeRequest(BaseModel):
    url: str


class IngestResponse(BaseModel):
    status: str
    chunks_indexed: int
    sources: list[str]


class SourceInfo(BaseModel):
    source: str
    chunks: int
