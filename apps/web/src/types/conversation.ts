import type { GeneratedPlan } from "./plan";

export interface ConversationTurn {
  conversation_id: string;
  action: "ask" | "generate";
  question: string | null;
  requirements: Record<string, unknown>;
  plan: GeneratedPlan | null;
}

export interface ConversationMessage {
  role: "user" | "assistant";
  content: string;
}

export interface Conversation {
  id: string;
  messages: ConversationMessage[];
  requirements: Record<string, unknown>;
  current_plan_id: string | null;
}
