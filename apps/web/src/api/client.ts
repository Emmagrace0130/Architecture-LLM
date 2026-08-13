import type { ChatMessage, ChatResponse } from "../types/chat";
import type { CodeAnswerResponse } from "../types/code";
import type {
  AdjacencyGraph,
  LayoutResponse,
  ProjectBrief,
  SpaceProgram,
} from "../types/floorplan";
import type { ComplianceReport } from "../types/compliance";
import type {
  Project,
  ProjectArtifact,
  ProjectCreate,
  ProjectDetail,
} from "../types/project";
import type { CheckoutSession, GeneratedPlan } from "../types/plan";
import type { Conversation, ConversationTurn } from "../types/conversation";
import { clearAuth, getToken } from "../stores/auth";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, method: string, body?: unknown): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(`${API_BASE_URL}${path}`, {
    method,
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (res.status === 401) {
    // Token missing/expired — drop it so the app returns to the login screen.
    clearAuth();
    throw new Error("Session expired — please log in again.");
  }
  if (!res.ok) {
    throw new Error(`${path} failed: ${res.status} ${await res.text()}`);
  }
  return res.status === 204 ? (undefined as T) : res.json();
}

function postJson<T>(path: string, body: unknown): Promise<T> {
  return request<T>(path, "POST", body);
}

// --- Auth ---

export async function login(email: string, password: string): Promise<string> {
  const res = await fetch(`${API_BASE_URL}/api/v1/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password }),
  });
  if (!res.ok) {
    if (res.status === 401) throw new Error("Incorrect email or password.");
    throw new Error(`Login failed: ${res.status}`);
  }
  return (await res.json()).access_token;
}

// --- Projects ---

export function listProjects(): Promise<Project[]> {
  return request("/api/v1/projects", "GET");
}

export function getProject(id: string): Promise<ProjectDetail> {
  return request(`/api/v1/projects/${id}`, "GET");
}

export function createProject(data: ProjectCreate): Promise<Project> {
  return request("/api/v1/projects", "POST", data);
}

export function deleteProject(id: string): Promise<void> {
  return request(`/api/v1/projects/${id}`, "DELETE");
}

export function saveArtifact(
  projectId: string,
  kind: string,
  data: unknown,
  note?: string,
): Promise<ProjectArtifact> {
  return request(`/api/v1/projects/${projectId}/artifacts`, "POST", { kind, data, note });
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

export function askCodeQuestion(
  query: string,
  opts: { jurisdiction?: string; codeFamily?: string } = {},
): Promise<CodeAnswerResponse> {
  return postJson("/api/v1/code/answer", {
    query,
    jurisdiction: opts.jurisdiction || null,
    code_family: opts.codeFamily || null,
  });
}

export function sendChatQuery(messages: ChatMessage[]): Promise<ChatResponse> {
  return postJson("/api/v1/chat/query", { messages });
}

export function fetchLlmHealth(): Promise<Record<string, unknown>> {
  return request("/healthz/llm", "GET");
}

// --- Generated plans (chat-to-plan + watermark unlock) ---

export function generatePlan(prompt: string, projectId: string): Promise<GeneratedPlan> {
  return postJson("/api/v1/plans", { prompt, project_id: projectId });
}

export function getPlan(planId: string, sessionId?: string): Promise<GeneratedPlan> {
  const query = sessionId ? `?session_id=${encodeURIComponent(sessionId)}` : "";
  return request(`/api/v1/plans/${planId}${query}`, "GET");
}

export function createCheckoutSession(planId: string): Promise<CheckoutSession> {
  return postJson(`/api/v1/plans/${planId}/checkout`, {});
}

export function listPlans(): Promise<GeneratedPlan[]> {
  return request("/api/v1/plans", "GET");
}

export async function downloadPlanPdf(planId: string): Promise<void> {
  const token = getToken();
  const res = await fetch(`${API_BASE_URL}/api/v1/plans/${planId}/pdf`, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error(`Download failed: ${res.status} ${await res.text()}`);
  }
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `baumhaus-plan-${planId.slice(0, 8)}.pdf`;
  a.click();
  URL.revokeObjectURL(url);
}

// --- Conversational plan generation (multi-turn intake) ---

export function postConversationMessage(
  projectId: string,
  message: string,
): Promise<ConversationTurn> {
  return postJson(`/api/v1/projects/${projectId}/conversation/messages`, { message });
}

export function getConversation(projectId: string): Promise<Conversation> {
  return request(`/api/v1/projects/${projectId}/conversation`, "GET");
}
