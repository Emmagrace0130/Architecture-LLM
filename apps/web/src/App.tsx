import { useState } from "react";
import { ChatPage } from "./features/chat/ChatPage";
import { CodeResearchPage } from "./features/code-search/CodeResearchPage";
import { FloorPlanPage } from "./features/floor-plan/FloorPlanPage";
import { ProjectsPage } from "./features/projects/ProjectsPage";
import { LoginPage } from "./features/auth/LoginPage";
import { useActiveProject } from "./stores/activeProject";
import { useAuth } from "./stores/auth";

type Tab = "projects" | "code" | "floorplan" | "chat";

function App() {
  const [tab, setTab] = useState<Tab>("projects");
  const activeProject = useActiveProject((s) => s.project);
  const token = useAuth((s) => s.token);
  const email = useAuth((s) => s.email);
  const logout = useAuth((s) => s.logout);

  if (!token) {
    return <LoginPage />;
  }

  return (
    <div className="app-shell">
      <nav className="app-nav">
        <span className="app-brand">Architecture AI</span>
        <div className="app-tabs">
          <button className="app-tab" onClick={() => setTab("projects")} disabled={tab === "projects"}>Projects</button>
          <button className="app-tab" onClick={() => setTab("code")} disabled={tab === "code"}>Code Research</button>
          <button className="app-tab" onClick={() => setTab("floorplan")} disabled={tab === "floorplan"}>Floor Plan</button>
          <button className="app-tab" onClick={() => setTab("chat")} disabled={tab === "chat"}>Chat</button>
        </div>
        <div className="app-meta">
          <span>{activeProject ? `Active: ${activeProject.name}` : "No active project"}</span>
          <span>{email}</span>
          <button className="btn btn-ghost btn-sm" onClick={logout}>Log out</button>
        </div>
      </nav>
      <main className="app-main">
        {tab === "projects" && <ProjectsPage />}
        {tab === "code" && <CodeResearchPage />}
        {tab === "floorplan" && <FloorPlanPage />}
        {tab === "chat" && <ChatPage />}
      </main>
    </div>
  );
}

export default App;
