import chromadb
from chromadb.config import Settings
import os
from dotenv import load_dotenv

load_dotenv()

CHROMA_PATH = os.getenv("CHROMA_PATH", "./chroma_db")

# This is the only setup needed — no server, just a local folder
client = chromadb.PersistentClient(path=CHROMA_PATH)

# One collection holds all your chunks
# get_or_create means it's safe to call multiple times
collection = client.get_or_create_collection(
    name="portfolio",
    metadata={"hnsw:space": "cosine"},  # cosine similarity — best for text
)


def add_chunks(chunks: list[dict]):
    """
    chunks = [
        {
            "id": "bio-chunk-0",
            "text": "Jeffrey has 20 years of experience...",
            "embedding": [0.23, -0.87, ...],
            "source": "bio.md"
        },
        ...
    ]
    """
    collection.upsert(
        ids=[c["id"] for c in chunks],
        documents=[c["text"] for c in chunks],
        embeddings=[c["embedding"] for c in chunks],
        metadatas=[{"source": c["source"]} for c in chunks],
    )
    print(f"✅ Stored {len(chunks)} chunks in ChromaDB")


def query(embedding: list[float], n_results: int = 4) -> list[dict]:
    """
    Returns the top n most semantically similar chunks
    """
    results = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    chunks = []
    for i, doc in enumerate(results["documents"][0]):
        chunks.append(
            {
                "text": doc,
                "source": results["metadatas"][0][i]["source"],
                "score": 1
                - results["distances"][0][i],  # convert distance to similarity
            }
        )

    return chunks


def delete_source(source: str):
    """
    Remove all chunks from a specific source — used when re-indexing
    """
    results = collection.get(where={"source": source})
    if results["ids"]:
        collection.delete(ids=results["ids"])
        print(f"🗑️  Deleted {len(results['ids'])} chunks from {source}")


def count() -> int:
    """
    Total number of chunks currently indexed
    """
    return collection.count()


def list_sources() -> list[dict]:
    """
    Returns all indexed sources and their chunk counts
    """
    results = collection.get(include=["metadatas"])
    source_counts = {}
    for meta in results["metadatas"]:
        src = meta["source"]
        source_counts[src] = source_counts.get(src, 0) + 1

    return [{"source": src, "chunks": count} for src, count in source_counts.items()]
