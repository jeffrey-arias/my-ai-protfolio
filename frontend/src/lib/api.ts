import type { GuardNotice } from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export interface ChatStreamHandlers {
  onToken: (text: string) => void;
  onSources: (sources: string[]) => void;
  onDone: () => void;
  onError: (message: string) => void;
  onGuard: (notice: GuardNotice) => void;
}

/**
 * Posts a chat message and consumes the backend's SSE stream, dispatching
 * to the given handlers as "token" / "sources" / "done" / "error" events
 * arrive, plus "guard" when the spam guard refuses a message. See backend/routers/chat.py for the event contract.
 */
export async function streamChat(
  message: string,
  sessionId: string,
  handlers: ChatStreamHandlers,
  signal?: AbortSignal
): Promise<void> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}/api/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, session_id: sessionId }),
      signal,
    });
  } catch {
    handlers.onError("Couldn't reach the server. Is the backend running?");
    return;
  }

  if (!response.ok || !response.body) {
    handlers.onError(`Request failed (${response.status})`);
    return;
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    let chunk: ReadableStreamReadResult<Uint8Array>;
    try {
      chunk = await reader.read();
    } catch {
      handlers.onError("The connection was lost. Please try again.");
      return;
    }
    const { value, done } = chunk;
    if (done) break;
    buffer += decoder.decode(value, { stream: true });

    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";

    for (const rawEvent of events) {
      let eventType = "message";
      let data = "";

      for (const line of rawEvent.split("\n")) {
        if (line.startsWith("event:")) eventType = line.slice(6).trim();
        else if (line.startsWith("data:")) data += line.slice(5).trim();
      }
      if (!data) continue;

      const parsed = JSON.parse(data);
      switch (eventType) {
        case "token":
          handlers.onToken(parsed.text);
          break;
        case "sources":
          handlers.onSources(parsed.sources ?? []);
          break;
        case "done":
          handlers.onDone();
          break;
        case "guard":
          handlers.onGuard(parsed as GuardNotice);
          break;
        case "error":
          handlers.onError(parsed.message ?? "Something went wrong");
          break;
      }
    }
  }
}
