import { useEffect, useRef, useState } from "react";
import { createCheckoutSession, generatePlan, getPlan } from "../../api/client";
import { ComplianceReportView } from "../floor-plan/ComplianceReportView";
import { useActiveProject } from "../../stores/activeProject";
import { usePendingUnlock } from "../../stores/pendingUnlock";
import type { GeneratedPlan } from "../../types/plan";

const STORAGE_KEY = "baumhaus_chat_entries";

type Entry =
  | { role: "user"; content: string }
  | { role: "assistant"; plan: GeneratedPlan }
  | { role: "assistant"; error: string };

function loadEntries(): Entry[] {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    return raw ? (JSON.parse(raw) as Entry[]) : [];
  } catch {
    return [];
  }
}

export function ChatPage() {
  const [entries, setEntries] = useState<Entry[]>(loadEntries);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);

  const activeProject = useActiveProject((s) => s.project);
  const pendingPlanId = usePendingUnlock((s) => s.planId);
  const pendingSessionId = usePendingUnlock((s) => s.sessionId);
  const clearPendingUnlock = usePendingUnlock((s) => s.set);
  const pollingRef = useRef(false);

  useEffect(() => {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(entries));
  }, [entries]);

  // Just back from Stripe Checkout: poll briefly for the unlock to land
  // (webhook or the API's own self-heal-on-fetch), then merge the refreshed
  // plan into whichever thread entry it belongs to.
  useEffect(() => {
    if (!pendingPlanId || pollingRef.current) return;
    pollingRef.current = true;

    (async () => {
      const planId = pendingPlanId;
      const sessionId = pendingSessionId ?? undefined;
      for (let attempt = 0; attempt < 8; attempt++) {
        try {
          const plan = await getPlan(planId, sessionId);
          if (plan.unlocked || attempt === 7) {
            setEntries((prev) =>
              prev.map((e) => ("plan" in e && e.plan.id === plan.id ? { role: "assistant", plan } : e)),
            );
            if (plan.unlocked) break;
          }
        } catch {
          // keep retrying until the attempt budget runs out
        }
        await new Promise((r) => setTimeout(r, 2000));
      }
      clearPendingUnlock(null, null);
      pollingRef.current = false;
    })();
  }, [pendingPlanId, pendingSessionId, clearPendingUnlock]);

  async function handleSend() {
    if (!input.trim() || loading || !activeProject) return;
    const prompt = input;
    setEntries((prev) => [...prev, { role: "user", content: prompt }]);
    setInput("");
    setLoading(true);

    try {
      const plan = await generatePlan(prompt, activeProject.id);
      setEntries((prev) => [...prev, { role: "assistant", plan }]);
    } catch (err) {
      setEntries((prev) => [
        ...prev,
        { role: "assistant", error: err instanceof Error ? err.message : "Unknown error" },
      ]);
    } finally {
      setLoading(false);
    }
  }

  async function handleUnlock(plan: GeneratedPlan) {
    try {
      const session = await createCheckoutSession(plan.id);
      window.location.href = session.checkout_url;
    } catch (err) {
      setEntries((prev) => [
        ...prev,
        { role: "assistant", error: err instanceof Error ? err.message : "Checkout failed" },
      ]);
    }
  }

  return (
    <div className="page" style={{ maxWidth: 720 }}>
      <h1>Chat</h1>
      <p className="text-muted text-sm" style={{ marginBottom: 12 }}>
        Describe a building and get back a watermarked schematic plan with a compliance check.
      </p>

      {!activeProject && (
        <p className="text-muted" style={{ marginBottom: 12 }}>
          No active project — set one in the Projects tab to generate a plan.
        </p>
      )}

      <div className="card stack" style={{ minHeight: 340 }}>
        {entries.length === 0 && <p className="empty">Describe what you're designing to get started.</p>}
        {entries.map((e, i) => {
          if (e.role === "user") {
            return (
              <div
                key={i}
                style={{
                  alignSelf: "flex-end",
                  maxWidth: "80%",
                  background: "var(--accent-bg)",
                  borderRadius: "var(--radius-md)",
                  padding: "8px 12px",
                }}
              >
                <div className="text-muted text-sm" style={{ marginBottom: 2 }}>You</div>
                <div style={{ whiteSpace: "pre-wrap" }}>{e.content}</div>
              </div>
            );
          }
          if ("error" in e) {
            return <p key={i} className="banner banner-danger">{e.error}</p>;
          }
          const plan = e.plan;
          return (
            <div key={i} style={{ alignSelf: "flex-start", maxWidth: "100%", width: "100%" }}>
              <div className="text-muted text-sm" style={{ marginBottom: 4 }}>BAUMHAUS</div>
              <div
                style={{ border: "1px solid var(--border)", borderRadius: "var(--radius-md)", overflowX: "auto" }}
                dangerouslySetInnerHTML={{ __html: (plan.unlocked && plan.svg_clean) || plan.svg_watermarked }}
              />
              <div style={{ marginTop: 8 }}>
                <ComplianceReportView report={plan.compliance} />
              </div>
              {plan.unlocked ? (
                <p className="badge badge-success" style={{ marginTop: 8 }}>unlocked</p>
              ) : (
                <button className="btn btn-primary" style={{ marginTop: 8 }} onClick={() => handleUnlock(plan)}>
                  Unlock full plan — ${(plan.price_cents / 100).toFixed(2)}
                </button>
              )}
            </div>
          );
        })}
        {loading && <p className="text-muted"><em>generating plan…</em></p>}
      </div>
      <div className="row" style={{ marginTop: 12 }}>
        <input
          className="input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          placeholder="Describe a building…"
          disabled={!activeProject}
        />
        <button className="btn btn-primary" onClick={handleSend} disabled={loading || !activeProject}>
          Send
        </button>
      </div>
    </div>
  );
}
