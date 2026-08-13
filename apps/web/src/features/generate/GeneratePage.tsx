import { useEffect, useRef, useState } from "react";
import {
  createCheckoutSession,
  createProject,
  getConversation,
  getPlan,
  listProjects,
  postConversationMessage,
} from "../../api/client";
import { ComplianceReportView } from "../floor-plan/ComplianceReportView";
import { useActiveProject } from "../../stores/activeProject";
import { usePendingUnlock } from "../../stores/pendingUnlock";
import type { GeneratedPlan } from "../../types/plan";
import type { Project } from "../../types/project";

type Entry =
  | { role: "user"; content: string }
  | { role: "assistant"; kind: "question"; question: string }
  | { role: "assistant"; kind: "plan"; plan: GeneratedPlan }
  | { role: "assistant"; kind: "error"; error: string };

function storageKey(projectId: string) {
  return `baumhaus_chat_entries_${projectId}`;
}

function loadCached(projectId: string): Entry[] {
  try {
    const raw = localStorage.getItem(storageKey(projectId));
    return raw ? (JSON.parse(raw) as Entry[]) : [];
  } catch {
    return [];
  }
}

export function GeneratePage() {
  const activeProject = useActiveProject((s) => s.project);
  const setActiveProject = useActiveProject((s) => s.setProject);
  const [entries, setEntries] = useState<Entry[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [loadingThread, setLoadingThread] = useState(false);

  const [projects, setProjects] = useState<Project[]>([]);
  const [newProjectName, setNewProjectName] = useState("");
  const [projectError, setProjectError] = useState<string | null>(null);

  useEffect(() => {
    if (activeProject) return;
    listProjects().then(setProjects).catch(() => {});
  }, [activeProject]);

  async function handleCreateProject() {
    if (!newProjectName.trim()) return;
    setProjectError(null);
    try {
      const project = await createProject({ name: newProjectName });
      setNewProjectName("");
      setActiveProject(project);
    } catch (e) {
      setProjectError(e instanceof Error ? e.message : String(e));
    }
  }

  const pendingPlanId = usePendingUnlock((s) => s.planId);
  const pendingSessionId = usePendingUnlock((s) => s.sessionId);
  const clearPendingUnlock = usePendingUnlock((s) => s.set);
  const pollingRef = useRef(false);

  // Rehydrate this project's conversation from the server (source of truth)
  // whenever the active project changes; localStorage is just a fast-path
  // cache so the thread isn't empty for an instant on load.
  useEffect(() => {
    if (!activeProject) {
      setEntries([]);
      return;
    }
    setEntries(loadCached(activeProject.id));
    setLoadingThread(true);

    (async () => {
      try {
        const conv = await getConversation(activeProject.id);
        const rehydrated: Entry[] = [];
        const lastGeneratedIndex = conv.messages.reduce(
          (acc, m, i) => (m.role === "assistant" && m.content === "(generated plan)" ? i : acc),
          -1,
        );
        for (let i = 0; i < conv.messages.length; i++) {
          const m = conv.messages[i];
          if (m.role === "user") {
            rehydrated.push({ role: "user", content: m.content });
          } else if (m.content === "(generated plan)") {
            if (i === lastGeneratedIndex && conv.current_plan_id) {
              const plan = await getPlan(conv.current_plan_id);
              rehydrated.push({ role: "assistant", kind: "plan", plan });
            } else {
              rehydrated.push({
                role: "assistant",
                kind: "question",
                question: "(an earlier version of this plan)",
              });
            }
          } else {
            rehydrated.push({ role: "assistant", kind: "question", question: m.content });
          }
        }
        setEntries(rehydrated);
        localStorage.setItem(storageKey(activeProject.id), JSON.stringify(rehydrated));
      } catch {
        // Keep whatever was cached locally if the server fetch fails.
      } finally {
        setLoadingThread(false);
      }
    })();
  }, [activeProject?.id]);

  useEffect(() => {
    if (!activeProject) return;
    localStorage.setItem(storageKey(activeProject.id), JSON.stringify(entries));
  }, [entries, activeProject?.id]);

  // Just back from Stripe Checkout: poll briefly for the unlock to land.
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
              prev.map((e) =>
                e.role === "assistant" && "plan" in e && e.plan.id === plan.id
                  ? { role: "assistant", kind: "plan", plan }
                  : e,
              ),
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
    const message = input;
    setEntries((prev) => [...prev, { role: "user", content: message }]);
    setInput("");
    setLoading(true);

    try {
      const turn = await postConversationMessage(activeProject.id, message);
      if (turn.action === "ask" && turn.question) {
        setEntries((prev) => [
          ...prev,
          { role: "assistant", kind: "question", question: turn.question! },
        ]);
      } else if (turn.plan) {
        setEntries((prev) => [...prev, { role: "assistant", kind: "plan", plan: turn.plan! }]);
      }
    } catch (err) {
      setEntries((prev) => [
        ...prev,
        { role: "assistant", kind: "error", error: err instanceof Error ? err.message : "Unknown error" },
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
        { role: "assistant", kind: "error", error: err instanceof Error ? err.message : "Checkout failed" },
      ]);
    }
  }

  return (
    <div className="page" style={{ maxWidth: 720 }}>
      <h1>Generate</h1>
      <p className="text-muted text-sm" style={{ marginBottom: 12 }}>
        Describe the house you want. BAUMHAUS will ask a follow-up question or two, then generate
        a real, code-checked schematic plan — free to iterate on, $100 to unlock the clean version
        and download a PDF.
      </p>

      {!activeProject && (
        <div className="card" style={{ marginBottom: 12 }}>
          <h3>Start a project</h3>
          {projectError && <p className="banner banner-danger">{projectError}</p>}
          {projects.length > 0 && (
            <div className="stack" style={{ marginBottom: 12 }}>
              <p className="text-muted text-sm">Pick up where you left off:</p>
              <ul className="list-plain stack">
                {projects.map((p) => (
                  <li key={p.id} className="row" style={{ justifyContent: "space-between" }}>
                    <span>{p.name}</span>
                    <button className="btn btn-sm" onClick={() => setActiveProject(p)}>Open</button>
                  </li>
                ))}
              </ul>
            </div>
          )}
          <p className="text-muted text-sm">Or start something new:</p>
          <div className="row">
            <input
              className="input"
              value={newProjectName}
              onChange={(e) => setNewProjectName(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleCreateProject()}
              placeholder="Project name"
            />
            <button className="btn btn-primary" onClick={handleCreateProject}>Create</button>
          </div>
        </div>
      )}

      <div className="card stack" style={{ minHeight: 340 }}>
        {loadingThread && <p className="text-muted text-sm"><em>loading conversation…</em></p>}
        {!loadingThread && entries.length === 0 && (
          <p className="empty">Describe what you're designing to get started.</p>
        )}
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
          if (e.kind === "error") {
            return <p key={i} className="banner banner-danger">{e.error}</p>;
          }
          if (e.kind === "question") {
            return (
              <div
                key={i}
                style={{
                  alignSelf: "flex-start",
                  maxWidth: "80%",
                  background: "var(--surface-muted)",
                  borderRadius: "var(--radius-md)",
                  padding: "8px 12px",
                }}
              >
                <div className="text-muted text-sm" style={{ marginBottom: 2 }}>BAUMHAUS</div>
                <div style={{ whiteSpace: "pre-wrap" }}>{e.question}</div>
              </div>
            );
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
        {loading && <p className="text-muted"><em>thinking…</em></p>}
      </div>
      <div className="row" style={{ marginTop: 12 }}>
        <input
          className="input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          placeholder="Describe a building, or ask for a change…"
          disabled={!activeProject}
        />
        <button className="btn btn-primary" onClick={handleSend} disabled={loading || !activeProject}>
          Send
        </button>
      </div>
    </div>
  );
}
