import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-005")
GOOGLE_CLOUD_PROJECT = os.getenv("GOOGLE_CLOUD_PROJECT")
GOOGLE_CLOUD_LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

_client: genai.Client | None = None


def _get_client() -> genai.Client:
    global _client
    if _client is None:
        _client = genai.Client(
            vertexai=True,
            project=GOOGLE_CLOUD_PROJECT,
            location=GOOGLE_CLOUD_LOCATION,
        )
    return _client


def embed_texts(texts: list[str], batch_size: int = 100) -> list[list[float]]:
    """
    Embeds a list of texts via Vertex AI, batching to stay under the API's
    per-request instance limit.
    """
    if not texts:
        return []

    client = _get_client()
    embeddings: list[list[float]] = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i : i + batch_size]
        response = client.models.embed_content(model=EMBEDDING_MODEL, contents=batch)
        embeddings.extend(e.values for e in response.embeddings)
    return embeddings


def embed_query(text: str) -> list[float]:
    return embed_texts([text])[0]
