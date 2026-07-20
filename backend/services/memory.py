import threading

MAX_TURNS = 6  # keep the last N user/assistant turn pairs per session

_lock = threading.Lock()
_sessions: dict[str, list[dict]] = {}


def get_history(session_id: str) -> list[dict]:
    """
    Returns the stored conversation turns for a session, oldest first.
    Each turn is {"role": "user" | "assistant", "content": str}.
    """
    with _lock:
        return list(_sessions.get(session_id, []))


def append_turn(session_id: str, user_message: str, assistant_message: str) -> None:
    """
    Records a completed user/assistant exchange, trimming to the most recent
    MAX_TURNS pairs.

    In-memory only — history resets on server restart and isn't shared
    across multiple backend instances.
    """
    with _lock:
        history = _sessions.setdefault(session_id, [])
        history.append({"role": "user", "content": user_message})
        history.append({"role": "assistant", "content": assistant_message})
        overflow = len(history) - MAX_TURNS * 2
        if overflow > 0:
            del history[:overflow]
