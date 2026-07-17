import type { ChatMessage, ChatResponse } from "../types/chat";
import type { CodeAnswerResponse } from "../types/code";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

export async function askCodeQuestion(
  query: string,
  opts: { jurisdiction?: string; codeFamily?: string } = {},
): Promise<CodeAnswerResponse> {
  const res = await fetch(`${API_BASE_URL}/api/v1/code/answer`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      query,
      jurisdiction: opts.jurisdiction || null,
      code_family: opts.codeFamily || null,
    }),
  });
  if (!res.ok) {
    throw new Error(`Code answer failed: ${res.status} ${await res.text()}`);
  }
  return res.json();
}

export async function sendChatQuery(messages: ChatMessage[]): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE_URL}/api/v1/chat/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ messages }),
  });

  if (!res.ok) {
    throw new Error(`Chat request failed: ${res.status} ${await res.text()}`);
  }

  return res.json();
}

export async function fetchLlmHealth(): Promise<Record<string, unknown>> {
  const res = await fetch(`${API_BASE_URL}/healthz/llm`);
  if (!res.ok) {
    throw new Error(`Health check failed: ${res.status}`);
  }
  return res.json();
}
