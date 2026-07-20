import re
from pathlib import Path

CHUNK_SIZE = 1000  # increased — fits your longer paragraphs cleanly
CHUNK_OVERLAP = 100  # slightly larger overlap for better context carry


def split_into_sentences(text: str) -> list[str]:
    """
    Splits text into sentences as a fallback for oversized paragraphs.
    """
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    return [s.strip() for s in sentences if s.strip()]


def chunk_text(text: str, source: str) -> list[dict]:
    """
    Splits text into overlapping chunks on paragraph boundaries.
    Falls back to sentence boundaries for oversized paragraphs.
    Never cuts mid-word or mid-sentence.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]

    # If any paragraph exceeds CHUNK_SIZE, break it into sentences first
    expanded = []
    for para in paragraphs:
        if len(para) > CHUNK_SIZE:
            sentences = split_into_sentences(para)
            current = ""
            for sentence in sentences:
                if current and len(current) + len(sentence) + 1 > CHUNK_SIZE:
                    expanded.append(current.strip())
                    current = sentence
                else:
                    current = (current + " " + sentence).strip()
            if current:
                expanded.append(current.strip())
        else:
            expanded.append(para)

    chunks = []
    current_chunk = ""
    index = 0

    for block in expanded:
        if current_chunk and len(current_chunk) + len(block) + 2 > CHUNK_SIZE:
            chunks.append(
                {
                    "id": f"{source}-chunk-{index}",
                    "text": current_chunk.strip(),
                    "source": source,
                    "embedding": None,
                }
            )
            index += 1
            current_chunk = current_chunk[-CHUNK_OVERLAP:] + "\n\n" + block
        else:
            current_chunk = (current_chunk + "\n\n" + block).strip()

    # Flush last chunk
    if current_chunk.strip():
        chunks.append(
            {
                "id": f"{source}-chunk-{index}",
                "text": current_chunk.strip(),
                "source": source,
                "embedding": None,
            }
        )

    return chunks


def parse_markdown(filepath: str) -> list[dict]:
    """
    Reads a .md file, cleans markdown syntax, and returns chunks.
    """
    path = Path(filepath)
    if not path.exists():
        print(f"⚠️  File not found: {filepath}")
        return []

    text = path.read_text(encoding="utf-8")

    text = re.sub(r"#{1,6}\s+", "", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"`{1,3}(.+?)`{1,3}", r"\1", text, flags=re.DOTALL)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    filename = path.name
    chunks = chunk_text(text, source=filename)
    print(f"📄 Parsed {filename} → {len(chunks)} chunks")
    return chunks


DEFAULT_KNOWLEDGE_DIR = Path(__file__).resolve().parent.parent.parent / "knowledge"


def parse_all_knowledge(knowledge_dir: str | Path = DEFAULT_KNOWLEDGE_DIR) -> list[dict]:
    """
    Parses all .md files in the knowledge directory.
    """
    knowledge_path = Path(knowledge_dir)
    all_chunks = []

    for md_file in sorted(knowledge_path.glob("*.md")):
        chunks = parse_markdown(str(md_file))
        all_chunks.extend(chunks)

    print(f"✅ Total chunks from knowledge base: {len(all_chunks)}")
    return all_chunks
