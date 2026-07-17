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
    <div style={{ maxWidth: 1000, margin: "1.5rem auto", padding: "0 16px", fontFamily: "sans-serif" }}>
      <h1>Floor-Plan Generator</h1>

      <div style={{ marginBottom: 12, fontSize: 14 }}>
        {activeProject ? (
          <span>
            Active project: <strong>{activeProject.name}</strong>{" "}
            <button
              onClick={saveToProject}
              disabled={!program && !layout}
              style={{ marginLeft: 8 }}
            >
              Save results to project
            </button>
            {saved && <span style={{ color: "#137333", marginLeft: 8 }}>{saved}</span>}
          </span>
        ) : (
          <span style={{ color: "#888" }}>
            No active project — set one in the Projects tab to save results.
          </span>
        )}
      </div>

      {/* Stage 1: Brief */}
      <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16 }}>
        <h3 style={{ marginTop: 0 }}>1. Project Brief</h3>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
          <label>Project name
            <input value={brief.project_name} onChange={(e) => set("project_name", e.target.value)} style={inp} />
          </label>
          <label>Building type
            <input value={brief.building_type} onChange={(e) => set("building_type", e.target.value)} style={inp} />
          </label>
          <label>Jurisdiction
            <input value={brief.jurisdiction ?? ""} onChange={(e) => set("jurisdiction", e.target.value)} style={inp} />
          </label>
          <label>Target area (sf)
            <input type="number" value={brief.target_area_sf} onChange={(e) => set("target_area_sf", Number(e.target.value))} style={inp} />
          </label>
          <label>Stories
            <input type="number" value={brief.stories} onChange={(e) => set("stories", Number(e.target.value))} style={inp} />
          </label>
          <label>Construction type
            <input value={brief.construction_type_candidate ?? ""} onChange={(e) => set("construction_type_candidate", e.target.value)} style={inp} />
          </label>
        </div>
        <button onClick={runProgram} disabled={!!busy} style={{ marginTop: 12 }}>
          Generate space program
        </button>
      </section>

      {busy && <p><em>{busy}</em></p>}
      {error && <p style={{ color: "red" }}>{error}</p>}

      {/* Stage 2: Program */}
      {program && (
        <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, marginTop: 16 }}>
          <h3 style={{ marginTop: 0 }}>2. Space Program ({program.spaces.length} spaces)</h3>
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
            <thead>
              <tr style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>
                <th>Space</th><th>Count</th><th>Area (sf)</th><th>Min width</th><th>Dept</th>
              </tr>
            </thead>
            <tbody>
              {program.spaces.map((s) => (
                <tr key={s.id} style={{ borderBottom: "1px solid #f0f0f0" }}>
                  <td>{s.name}</td><td>{s.count}</td><td>{s.target_area_sf}</td>
                  <td>{s.min_width_ft ?? "—"}</td><td>{s.department ?? "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <button onClick={runLayout} disabled={!!busy} style={{ marginTop: 12 }}>
            Solve layout
          </button>
        </section>
      )}

      {/* Stage 3: Layout */}
      {layout && (
        <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, marginTop: 16 }}>
          <h3 style={{ marginTop: 0 }}>3. Schematic Layout</h3>
          <p style={{ fontSize: 14, color: "#555" }}>
            Total {layout.validation.total_area_sf} sf ·{" "}
            {layout.validation.ok ? "no blocking errors" : "has errors"} ·{" "}
            {layout.validation.warnings.length} warnings
          </p>
          <div
            style={{ overflowX: "auto", border: "1px solid #eee", borderRadius: 6 }}
            dangerouslySetInnerHTML={{ __html: layout.svg }}
          />
          {layout.validation.warnings.length > 0 && (
            <ul style={{ fontSize: 13 }}>
              {layout.validation.warnings.map((w, i) => (
                <li key={i} style={{ color: w.severity === "warning" ? "#a60" : "#666" }}>
                  [{w.check}] {w.message}
                </li>
              ))}
            </ul>
          )}
        </section>
      )}

      {/* Stage 4: Compliance */}
      {compliance && (
        <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, marginTop: 16 }}>
          <h3 style={{ marginTop: 0 }}>4. Compliance Report</h3>
          <ComplianceReportView report={compliance} />
        </section>
      )}
    </div>
  );
}

const inp: React.CSSProperties = { display: "block", width: "100%", padding: 6, marginTop: 2 };
