MAX_RETRIES = 1


def route_after_grade(state: dict) -> str:
    """
    If grading left no relevant chunks and we haven't exhausted retries,
    loop back to retrieve (with a wider k). Otherwise proceed to end.
    """
    if not state["graded"] and state["retry_count"] <= MAX_RETRIES:
        return "retrieve"
    return "end"
