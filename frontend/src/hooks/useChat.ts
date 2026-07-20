"use client";

import { useCallback, useState } from "react";
import { streamChat } from "@/lib/api";
import type { ChatMessage } from "@/types";

function createId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return Math.random().toString(36).slice(2);
}

function getSessionId(): string {
  if (typeof window === "undefined") return createId();
  const stored = window.localStorage.getItem("chat_session_id");
  if (stored) return stored;
  const fresh = createId();
  window.localStorage.setItem("chat_session_id", fresh);
  return fresh;
}

export function useChat() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isStreaming, setIsStreaming] = useState(false);
  const [sessionId] = useState(getSessionId);

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || isStreaming) return;

      const userMessage: ChatMessage = { id: createId(), role: "user", content: trimmed };
      const assistantId = createId();
      const assistantMessage: ChatMessage = {
        id: assistantId,
        role: "assistant",
        content: "",
        pending: true,
      };

      setMessages((prev) => [...prev, userMessage, assistantMessage]);
      setIsStreaming(true);

      await streamChat(trimmed, sessionId, {
        onToken: (chunk) => {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId ? { ...m, content: m.content + chunk, pending: false } : m
            )
          );
        },
        onSources: (sources) => {
          setMessages((prev) => prev.map((m) => (m.id === assistantId ? { ...m, sources } : m)));
        },
        onDone: () => {
          setIsStreaming(false);
        },
        onError: (message) => {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId
                ? {
                    ...m,
                    content: m.content || `Sorry, something went wrong: ${message}`,
                    pending: false,
                  }
                : m
            )
          );
          setIsStreaming(false);
        },
      });
    },
    [isStreaming, sessionId]
  );

  return { messages, sendMessage, isStreaming };
}
