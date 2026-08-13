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
    <div className="page">
      <div className="page-header">
        <h1>Projects</h1>
      </div>
      {error && <p className="banner banner-danger" style={{ marginBottom: 16 }}>{error}</p>}

      <section className="card">
        <h3>New project</h3>
        <div className="grid-2">
          <input className="input" placeholder="Project name" value={name} onChange={(e) => setName(e.target.value)} />
          <input className="input" placeholder="Building type" value={buildingType} onChange={(e) => setBuildingType(e.target.value)} />
          <input className="input" placeholder="Jurisdiction" value={jurisdiction} onChange={(e) => setJurisdiction(e.target.value)} />
          <input className="input" type="number" placeholder="Target area (sf)" value={targetArea} onChange={(e) => setTargetArea(Number(e.target.value))} />
        </div>
        <button className="btn btn-primary" onClick={handleCreate} style={{ marginTop: 12 }}>Create</button>
      </section>

      <section className="card">
        <h3>All projects ({projects.length})</h3>
        {projects.length === 0 && <p className="empty">No projects yet.</p>}
        <ul className="list-plain">
          {projects.map((p) => (
            <li key={p.id} className="row" style={{ padding: "10px 0", borderBottom: "1px solid var(--surface-muted)" }}>
              <div style={{ flex: 1 }}>
                <strong>{p.name}</strong>{" "}
                {activeProject?.id === p.id && <span className="badge badge-success">active</span>}
                <div className="text-muted text-sm">
                  {p.building_type} · {p.jurisdiction} · {p.target_area_sf} sf
                </div>
              </div>
              <button className="btn btn-sm" onClick={() => setActiveProject(p)} disabled={activeProject?.id === p.id}>Set active</button>
              <button className="btn btn-sm" onClick={() => handleOpen(p.id)}>Open</button>
              <button className="btn btn-sm btn-danger" onClick={() => handleDelete(p.id)}>Delete</button>
            </li>
          ))}
        </ul>
      </section>

      {detail && (
        <section className="card">
          <h3>{detail.name} — saved artifacts ({detail.artifacts.length})</h3>
          {detail.artifacts.length === 0 && <p className="empty">Nothing saved yet. Generate a plan in the Floor Plan tab with this project active.</p>}
          <ul className="list-plain text-sm">
            {detail.artifacts.map((a) => (
              <li key={a.id} style={{ padding: "4px 0" }}>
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
