from typing import TypedDict


class GraphState(TypedDict):
    question: str
    history: list[dict]
    retrieved: list[dict]
    graded: list[dict]
    retry_count: int
