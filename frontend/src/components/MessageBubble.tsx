import type { ChatMessage } from "@/types";
import { Markdown } from "./Markdown";
import { SourceBadge } from "./SourceBadge";

export function MessageBubble({ message }: { message: ChatMessage }) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-[85%] break-words rounded-2xl px-4 py-2.5 text-sm leading-relaxed ${
          isUser
            ? "whitespace-pre-wrap bg-zinc-900 text-zinc-50 dark:bg-zinc-100 dark:text-zinc-900"
            : message.notice
              ? "border border-amber-300 bg-amber-50 text-amber-900 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-100"
              : "bg-zinc-100 text-zinc-900 dark:bg-zinc-800 dark:text-zinc-100"
        }`}
      >
        {message.pending ? (
          <span className="inline-flex gap-1 py-1">
            <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-current [animation-delay:-0.3s]" />
            <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-current [animation-delay:-0.15s]" />
            <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-current" />
          </span>
        ) : isUser ? (
          message.content
        ) : (
          <Markdown>{message.content}</Markdown>
        )}

        {!!message.sources?.length && (
          <div className="mt-2 flex flex-wrap gap-1.5">
            {message.sources.map((source) => (
              <SourceBadge key={source} source={source} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default MessageBubble;
