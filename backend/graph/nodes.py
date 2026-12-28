import json

import anthropic

from services.embeddings import embed_query
from services.vectorstore import query as vectorstore_query

GRADER_MODEL = "claude-haiku-5-5"  # cheap, fast relevance grading

INITIAL_K = 4
RETRY_K = 8

_client = anthropic.Anthropic()

GRADE_SCHEMA = {
    "type": "object",
    "properties": {
        "relevant_indices": {
            "type": "array",
            "items": {"type": "integer"},
            "description": "0-based indices of the chunks that are actually relevant to the question",
        }
    },
    "required": ["relevant_indices"],
    "additionalProperties": False,
}


def retrieve_node(state: dict) -> dict:
    """
    Embeds the question and pulls the top-k similar chunks from Chroma.
    Widens k on retry so a second pass has more candidates to grade.
    """
    k = RETRY_K if state["retry_count"] > 0 else INITIAL_K
    embedding = embed_query(state["question"])
    retrieved = vectorstore_query(embedding, n_results=k)
    return {"retrieved": retrieved}


def grade_node(state: dict) -> dict:
    """
    Asks Claude to pick which retrieved chunks are actually relevant to the
    question. Grounds the final answer only in chunks that survive this pass.
    """
    retrieved = state["retrieved"]
    if not retrieved:
        return {"graded": [], "retry_count": state["retry_count"] + 1}

    listing = "\n\n".join(
        f"[{i}] (source: {chunk['source']})\n{chunk['text']}"
        for i, chunk in enumerate(retrieved)
    )
    response = _client.messages.create(
        model=GRADER_MODEL,
        max_tokens=2048,  # room for adaptive thinking plus the small JSON answer
        output_config={
            "effort": "low",
            "format": {"type": "json_schema", "schema": GRADE_SCHEMA},
        },
        messages=[
            {
                "role": "user",
                "content": (
                    f"Question: {state['question']}\n\n"
                    "Below are candidate context chunks retrieved for this question. "
                    "Return the indices of chunks that are actually relevant and useful "
                    f"for answering it — omit chunks that are off-topic.\n\n{listing}"
                ),
            }
        ],
    )
    if response.stop_reason != "end_turn":
        # Refusal, schema failure or truncation: ground the answer in nothing
        # rather than in chunks nobody vetted.
        return {"graded": [], "retry_count": state["retry_count"] + 1}
    try:
        text = next(block.text for block in response.content if block.type == "text")
        relevant_indices = set(json.loads(text).get("relevant_indices", []))
    except (StopIteration, json.JSONDecodeError):
        return {"graded": [], "retry_count": state["retry_count"] + 1}
    graded = [chunk for i, chunk in enumerate(retrieved) if i in relevant_indices]

    if not graded:
        return {"graded": [], "retry_count": state["retry_count"] + 1}

    return {"graded": graded}
