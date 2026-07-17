import { useEffect, useState } from "react";
import {
  createProject,
  deleteProject,
  getProject,
  listProjects,
} from "../../api/client";
import { useActiveProject } from "../../stores/activeProject";
import type { Project, ProjectDetail } from "../../types/project";

export function ProjectsPage() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [detail, setDetail] = useState<ProjectDetail | null>(null);
  const [name, setName] = useState("");
  const [buildingType, setBuildingType] = useState("Outpatient clinic");
  const [jurisdiction, setJurisdiction] = useState("Knoxville, Tennessee");
  const [targetArea, setTargetArea] = useState(8500);
  const [error, setError] = useState<string | null>(null);

  const activeProject = useActiveProject((s) => s.project);
  const setActiveProject = useActiveProject((s) => s.setProject);

  async function refresh() {
    try {
      setProjects(await listProjects());
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleCreate() {
    if (!name.trim()) return;
    setError(null);
    try {
      const created = await createProject({
        name,
        building_type: buildingType,
        jurisdiction,
        target_area_sf: targetArea,
        brief: { occupancy_candidates: ["B"] },
      });
      setName("");
      await refresh();
      setActiveProject(created);
    } catch (e) {
      setError(e instanceof Error ? e.message : String(e));
    }
  }

  async function handleOpen(id: string) {
    setDetail(await getProject(id));
  }

  async function handleDelete(id: string) {
    await deleteProject(id);
    if (activeProject?.id === id) setActiveProject(null);
    if (detail?.id === id) setDetail(null);
    await refresh();
  }

  return (
    <div style={{ maxWidth: 1000, margin: "1.5rem auto", padding: "0 16px", fontFamily: "sans-serif" }}>
      <h1>Projects</h1>
      {error && <p style={{ color: "red" }}>{error}</p>}

      <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, marginBottom: 16 }}>
        <h3 style={{ marginTop: 0 }}>New project</h3>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
          <input placeholder="Project name" value={name} onChange={(e) => setName(e.target.value)} style={inp} />
          <input placeholder="Building type" value={buildingType} onChange={(e) => setBuildingType(e.target.value)} style={inp} />
          <input placeholder="Jurisdiction" value={jurisdiction} onChange={(e) => setJurisdiction(e.target.value)} style={inp} />
          <input type="number" placeholder="Target area (sf)" value={targetArea} onChange={(e) => setTargetArea(Number(e.target.value))} style={inp} />
        </div>
        <button onClick={handleCreate} style={{ marginTop: 12 }}>Create</button>
      </section>

      <section>
        <h3>All projects ({projects.length})</h3>
        {projects.length === 0 && <p style={{ color: "#888" }}>No projects yet.</p>}
        <ul style={{ listStyle: "none", padding: 0 }}>
          {projects.map((p) => (
            <li key={p.id} style={{ display: "flex", alignItems: "center", gap: 8, padding: "6px 0", borderBottom: "1px solid #f0f0f0" }}>
              <div style={{ flex: 1 }}>
                <strong>{p.name}</strong>{" "}
                {activeProject?.id === p.id && <span style={{ color: "#137333", fontSize: 12 }}>● active</span>}
                <div style={{ fontSize: 12, color: "#888" }}>
                  {p.building_type} · {p.jurisdiction} · {p.target_area_sf} sf
                </div>
              </div>
              <button onClick={() => setActiveProject(p)} disabled={activeProject?.id === p.id}>Set active</button>
              <button onClick={() => handleOpen(p.id)}>Open</button>
              <button onClick={() => handleDelete(p.id)} style={{ color: "#b00020" }}>Delete</button>
            </li>
          ))}
        </ul>
      </section>

      {detail && (
        <section style={{ border: "1px solid #ddd", borderRadius: 8, padding: 16, marginTop: 16 }}>
          <h3 style={{ marginTop: 0 }}>{detail.name} — saved artifacts ({detail.artifacts.length})</h3>
          {detail.artifacts.length === 0 && <p style={{ color: "#888" }}>Nothing saved yet. Generate a plan in the Floor Plan tab with this project active.</p>}
          <ul style={{ fontSize: 14 }}>
            {detail.artifacts.map((a) => (
              <li key={a.id}>
                <strong>{a.kind}</strong> — {new Date(a.created_at).toLocaleString()}
                {a.note ? ` (${a.note})` : ""}
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

const inp: React.CSSProperties = { padding: 6 };
