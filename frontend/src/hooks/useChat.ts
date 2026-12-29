"use client";

import { useCallback, useState, useSyncExternalStore } from "react";
import { streamChat } from "@/lib/api";
import type { ChatMessage } from "@/types";

const BLOCKED_KEY = "chat_blocked_until";
const BLOCKED_EVENT = "chat-blocked-change";

// The blocked flag lives in localStorage so it survives reloads; the server
// enforces the block regardless.
function subscribeBlocked(onChange: () => void): () => void {
  window.addEventListener(BLOCKED_EVENT, onChange);
  window.addEventListener("storage", onChange);
  return () => {
    window.removeEventListener(BLOCKED_EVENT, onChange);
    window.removeEventListener("storage", onChange);
  };
}

function isBlockedNow(): boolean {
  return Number(window.localStorage.getItem(BLOCKED_KEY) ?? 0) > Date.now();
}

function markBlocked(seconds: number): void {
  window.localStorage.setItem(BLOCKED_KEY, String(Date.now() + seconds * 1000));
  window.dispatchEvent(new Event(BLOCKED_EVENT));
}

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
  const isBlocked = useSyncExternalStore(subscribeBlocked, isBlockedNow, () => false);

  const sendMessage = useCallback(
    async (text: string) => {
      const trimmed = text.trim();
      if (!trimmed || isStreaming || isBlocked) return;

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
        onGuard: (notice) => {
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantId
                ? { ...m, content: notice.message, pending: false, notice: true }
                : m
            )
          );
          if (notice.action === "blocked") markBlocked(notice.retry_after ?? 86_400);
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

      // The input is locked while streaming, so always unlock it here, even if
      // the connection closed without a "done" or "error" event.
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantId && m.pending
            ? { ...m, content: "Sorry, no reply came back. Please try again.", pending: false }
            : m
        )
      );
      setIsStreaming(false);
    },
    [isStreaming, isBlocked, sessionId]
  );

  return { messages, sendMessage, isStreaming, isBlocked };
}
