import json
import uuid

import anthropic
from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse

from graph.builder import build_graph
from models.schemas import ChatRequest
from services import guard
from services.memory import append_turn, get_history

router = APIRouter(prefix="/api/chat", tags=["chat"])

_client = anthropic.Anthropic()
_graph = build_graph()

SYSTEM_PROMPT = """You are the AI assistant on Jeffrey Arias's portfolio site. Answer questions \
about Jeffrey as a freelance AI and full-stack engineer, using ONLY the context provided in each \
user turn. Speak about Jeffrey in the third person. If the context doesn't contain the answer, say \
you don't have that information and suggest reaching out to Jeffrey directly at \
j.arias@templi.com — do not invent experience, projects, or skills that aren't in the context. \
Keep answers concise and conversational."""


def _format_context(chunks: list[dict]) -> str:
    if not chunks:
        return "No relevant context was found for this question."
    return "\n\n---\n\n".join(f"[Source: {c['source']}]\n{c['text']}" for c in chunks)


def _sse(event: str, data: dict) -> str:
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post("")
def chat(payload: ChatRequest, request: Request):
    session_id = payload.session_id or str(uuid.uuid4())
    verdict = guard.screen(request, session_id, payload.message)

    if not verdict.allowed:
        # Answer with a guard notice instead of calling the RAG pipeline.
        def refused():
            yield _sse(
                "guard",
                {
                    "action": verdict.action,
                    "message": verdict.message,
                    "retry_after": verdict.retry_after,
                    "session_id": session_id,
                },
            )
            yield _sse("done", {})

        return StreamingResponse(refused(), media_type="text/event-stream")

    history = get_history(session_id)

    def stream():
        try:
            result = _graph.invoke(
                {
                    "question": payload.message,
                    "history": history,
                    "retrieved": [],
                    "graded": [],
                    "retry_count": 0,
                }
            )
            graded = result["graded"]
            context = _format_context(graded)

            messages = history + [
                {
                    "role": "user",
                    "content": f"Context:\n{context}\n\nQuestion: {payload.message}",
                }
            ]

            answer_parts: list[str] = []
            with _client.messages.stream(
                model="claude-opus-4-8",
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=messages,
                output_config={"effort": "low"},
            ) as stream_resp:
                for text in stream_resp.text_stream:
                    answer_parts.append(text)
                    yield _sse("token", {"text": text})

            answer = "".join(answer_parts)
            append_turn(session_id, payload.message, answer)

            sources = sorted({c["source"] for c in graded})
            yield _sse("sources", {"sources": sources, "session_id": session_id})
            yield _sse("done", {})
        except Exception as exc:  # surface failures to the client instead of a silent stream close
            yield _sse("error", {"message": str(exc)})

    return StreamingResponse(stream(), media_type="text/event-stream")
