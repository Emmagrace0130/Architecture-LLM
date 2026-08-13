import { useEffect, useState } from "react";
import {
  evaluateCompliance,
  generateAdjacency,
  generateLayout,
  generateProgram,
  saveArtifact,
} from "../../api/client";
import type {
  LayoutResponse,
  ProjectBrief,
  SpaceProgram,
} from "../../types/floorplan";
import type { ComplianceReport } from "../../types/compliance";
import { useActiveProject } from "../../stores/activeProject";
import { ComplianceReportView } from "./ComplianceReportView";

const DEFAULT_BRIEF: ProjectBrief = {
  project_name: "Community Clinic",
  jurisdiction: "Knoxville, Tennessee",
  building_type: "Outpatient clinic",
  occupancy_candidates: ["B"],
  stories: 1,
  target_area_sf: 8500,
  construction_type_candidate: "V-B",
  program: [],
  site_constraints: [],
  design_preferences: [],
};

export function FloorPlanPage() {
  const [brief, setBrief] = useState<ProjectBrief>(DEFAULT_BRIEF);
  const [program, setProgram] = useState<SpaceProgram | null>(null);
  const [layout, setLayout] = useState<LayoutResponse | null>(null);
  const [compliance, setCompliance] = useState<ComplianceReport | null>(null);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState<string | null>(null);

  const activeProject = useActiveProject((s) => s.project);

  // Prefill the brief from the active project when it changes.
  useEffect(() => {
    if (!activeProject) return;
    setBrief((b) => ({
      ...b,
      project_name: activeProject.name,
      jurisdiction: activeProject.jurisdiction ?? b.jurisdiction,
      building_type: activeProject.building_type ?? b.building_type,
      stories: activeProject.stories ?? b.stories,
      target_area_sf: activeProject.target_area_sf ?? b.target_area_sf,
    }));
  }, [activeProject]);

  function set<K extends keyof ProjectBrief>(key: K, value: ProjectBrief[K]) {
    setBrief((b) => ({ ...b, [key]: value }));
  }

  async function saveToProject() {
    if (!activeProject) return;
    setError(null);
    try {
      if (program) await saveArtifact(activeProject.id, "program", program);
      if (layout) await saveArtifact(activeProject.id, "layout", layout.geometry);
      if (compliance) await saveArtifact(activeProject.id, "compliance", compliance);
      setSaved(`Saved to “${activeProject.name}” at ${new Date().toLocaleTimeString()}`);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  async function runProgram() {
    setBusy("Generating space program…");
    setError(null);
    setLayout(null);
    setCompliance(null);
    try {
      setProgram(await generateProgram(brief));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(null);
    }
  }

  async function runLayout() {
    if (!program) return;
    setBusy("Solving layout…");
    setError(null);
    setCompliance(null);
    try {
      const adjacency = await generateAdjacency(brief, program).catch(() => null);
      const result = await generateLayout(program, adjacency);
      setLayout(result);
      setBusy("Checking compliance…");
      setCompliance(await evaluateCompliance(brief, program, result.geometry));
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    } finally {
      setBusy(null);
    }
  }

  return (
    <div className="page">
      <h1>Floor-Plan Generator</h1>

      <div className="text-sm" style={{ marginBottom: 16 }}>
        {activeProject ? (
          <span className="row">
            Active project: <strong>{activeProject.name}</strong>
            <button
              className="btn btn-sm"
              onClick={saveToProject}
              disabled={!program && !layout}
            >
              Save results to project
            </button>
            {saved && <span style={{ color: "var(--success)" }}>{saved}</span>}
          </span>
        ) : (
          <span className="text-muted">
            No active project — set one in the Projects tab to save results.
          </span>
        )}
      </div>

      {/* Stage 1: Brief */}
      <section className="card">
        <h3>1. Project Brief</h3>
        <div className="grid-2">
          <label className="field">Project name
            <input className="input" value={brief.project_name} onChange={(e) => set("project_name", e.target.value)} />
          </label>
          <label className="field">Building type
            <input className="input" value={brief.building_type} onChange={(e) => set("building_type", e.target.value)} />
          </label>
          <label className="field">Jurisdiction
            <input className="input" value={brief.jurisdiction ?? ""} onChange={(e) => set("jurisdiction", e.target.value)} />
          </label>
          <label className="field">Target area (sf)
            <input className="input" type="number" value={brief.target_area_sf} onChange={(e) => set("target_area_sf", Number(e.target.value))} />
          </label>
          <label className="field">Stories
            <input className="input" type="number" value={brief.stories} onChange={(e) => set("stories", Number(e.target.value))} />
          </label>
          <label className="field">Construction type
            <input className="input" value={brief.construction_type_candidate ?? ""} onChange={(e) => set("construction_type_candidate", e.target.value)} />
          </label>
        </div>
        <button className="btn btn-primary" onClick={runProgram} disabled={!!busy} style={{ marginTop: 12 }}>
          Generate space program
        </button>
      </section>

      {busy && <p className="text-muted" style={{ marginTop: 12 }}><em>{busy}</em></p>}
      {error && <p className="banner banner-danger" style={{ marginTop: 12 }}>{error}</p>}

      {/* Stage 2: Program */}
      {program && (
        <section className="card">
          <h3>2. Space Program ({program.spaces.length} spaces)</h3>
          <table className="table">
            <thead>
              <tr>
                <th>Space</th><th>Count</th><th>Area (sf)</th><th>Min width</th><th>Dept</th>
              </tr>
            </thead>
            <tbody>
              {program.spaces.map((s) => (
                <tr key={s.id}>
                  <td>{s.name}</td><td>{s.count}</td><td>{s.target_area_sf}</td>
                  <td>{s.min_width_ft ?? "—"}</td><td>{s.department ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <button className="btn btn-primary" onClick={runLayout} disabled={!!busy} style={{ marginTop: 12 }}>
            Solve layout
          </button>
        </section>
      )}

      {/* Stage 3: Layout */}
      {layout && (
        <section className="card">
          <h3>3. Schematic Layout</h3>
          <p className="text-muted text-sm">
            Total {layout.validation.total_area_sf} sf ·{" "}
            {layout.validation.ok ? "no blocking errors" : "has errors"} ·{" "}
            {layout.validation.warnings.length} warnings
          </p>
          <div
            style={{ overflowX: "auto", border: "1px solid var(--border)", borderRadius: "var(--radius-sm)", marginTop: 8 }}
            dangerouslySetInnerHTML={{ __html: layout.svg }}
          />
          {layout.validation.warnings.length > 0 && (
            <ul className="list-plain text-sm" style={{ marginTop: 8 }}>
              {layout.validation.warnings.map((w, i) => (
                <li key={i} style={{ color: w.severity === "warning" ? "var(--warning)" : "var(--text-muted)" }}>
                  [{w.check}] {w.message}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {/* Stage 4: Compliance */}
      {compliance && (
        <section className="card">
          <h3>4. Compliance Report</h3>
          <ComplianceReportView report={compliance} />
        </section>
      )}
    </div>
  );
}
