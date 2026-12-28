export type ChatRole = "user" | "assistant";

export interface ChatMessage {
  id: string;
  role: ChatRole;
  content: string;
  sources?: string[];
  pending?: boolean;
  /** A notice from the spam guard rather than a normal answer. */
  notice?: boolean;
}

export type GuardAction =
  | "off_topic"
  | "warn"
  | "rate_limited"
  | "blocked"
  | "unavailable";

export interface GuardNotice {
  action: GuardAction;
  message: string;
  retry_after: number | null;
}
