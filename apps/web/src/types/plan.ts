import type { ComplianceReport } from "./compliance";

export interface GeneratedPlan {
  id: string;
  project_id: string | null;
  prompt: string;
  brief: Record<string, unknown>;
  program: Record<string, unknown>;
  adjacency: Record<string, unknown> | null;
  validation: Record<string, unknown>;
  compliance: ComplianceReport;
  svg_watermarked: string;
  svg_clean: string | null;
  unlocked: boolean;
  price_cents: number;
  currency: string;
  created_at: string;
}

export interface CheckoutSession {
  checkout_url: string;
  session_id: string;
}
