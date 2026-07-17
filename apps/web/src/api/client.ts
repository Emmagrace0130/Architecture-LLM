import type { ChatMessage, ChatResponse } from "../types/chat";
import type { CodeAnswerResponse } from "../types/code";
import type {
  AdjacencyGraph,
  LayoutResponse,
  ProjectBrief,
  SpaceProgram,
} from "../types/floorplan";
import type { ComplianceReport } from "../types/compliance";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function postJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${API_BASE_URL}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    throw new Error(`${path} failed: ${res.status} ${await res.text()}`);
  }
  return res.json();
}

export function generateProgram(brief: ProjectBrief): Promise<SpaceProgram> {
  return postJson("/api/v1/floorplan/program/generate", { brief });
}

export function generateAdjacency(
  brief: ProjectBrief,
  program: SpaceProgram,
): Promise<AdjacencyGraph> {
  return postJson("/api/v1/floorplan/adjacency/generate", { brief, program });
}

export function generateLayout(
  program: SpaceProgram,
  adjacency: AdjacencyGraph | null,
  aspectRatio = 1.5,
): Promise<LayoutResponse> {
  return postJson("/api/v1/floorplan/layout/generate", {
    program,
    adjacency,
    aspect_ratio: aspectRatio,
  });
}

export function evaluateCompliance(
  brief: ProjectBrief,
  program: SpaceProgram,
  geometry: unknown,
): Promise<ComplianceReport> {
  return postJson("/api/v1/compliance/evaluate", { brief, program, geometry });
}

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
