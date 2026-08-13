import { useEffect, useState } from "react";
import { getProject, listPlans } from "../../api/client";
import { useActiveProject } from "../../stores/activeProject";
import type { GeneratedPlan } from "../../types/plan";

function countRooms(program: Record<string, unknown>): { beds: number; baths: number } {
  const spaces = (program.spaces as Array<{ id?: string; name?: string; count?: number }>) ?? [];
  let beds = 0;
  let baths = 0;
  for (const s of spaces) {
    const key = `${s.id ?? ""} ${s.name ?? ""}`.toLowerCase();
    const count = s.count ?? 1;
    if (key.includes("bed")) beds += count;
    else if (key.includes("bath")) baths += count;
  }
  return { beds, baths };
}

export function MyPlansPage({ onOpenInGenerate }: { onOpenInGenerate: () => void }) {
  const [plans, setPlans] = useState<GeneratedPlan[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const setActiveProject = useActiveProject((s) => s.setProject);

  useEffect(() => {
    listPlans()
      .then(setPlans)
      .catch((e) => setError(e instanceof Error ? e.message : String(e)))
      .finally(() => setLoading(false));
  }, []);

  async function handleOpen(plan: GeneratedPlan) {
    if (!plan.project_id) return;
    try {
      const project = await getProject(plan.project_id);
      setActiveProject(project);
      onOpenInGenerate();
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  return (
    <div className="page">
      <div className="page-header">
        <h1>My Plans</h1>
      </div>
      {error && <p className="banner banner-danger" style={{ marginBottom: 16 }}>{error}</p>}
      {loading && <p className="text-muted"><em>loading…</em></p>}
      {!loading && plans.length === 0 && <p className="empty">No plans generated yet — try the Generate tab.</p>}

      <div className="stack">
        {plans.map((plan) => {
          const { beds, baths } = countRooms(plan.program);
          const sqft = (plan.brief.target_area_sf as number | undefined) ?? null;
          const stories = (plan.brief.stories as number | undefined) ?? 1;
          return (
            <div key={plan.id} className="card row" style={{ alignItems: "flex-start", gap: 16 }}>
              <div
                style={{ width: 160, height: 120, overflow: "hidden", flexShrink: 0, border: "1px solid var(--border)", borderRadius: "var(--radius-sm)", background: "var(--surface-muted)" }}
                dangerouslySetInnerHTML={{ __html: plan.svg_watermarked }}
              />
              <div style={{ flex: 1 }}>
                <strong>{(plan.brief.project_name as string) || "Untitled Plan"}</strong>{" "}
                {plan.unlocked && <span className="badge badge-success">unlocked</span>}
                <div className="text-muted text-sm">
                  {sqft ? `${sqft.toFixed(0)} sf` : "—"} · {beds} bed · {baths} bath · {stories} story
                </div>
                <div className="text-muted text-sm">
                  {new Date(plan.created_at).toLocaleString()}
                </div>
                <button className="btn btn-sm" style={{ marginTop: 8 }} onClick={() => handleOpen(plan)}>
                  Open in Generate
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
