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
    <div style={{ fontFamily: "sans-serif" }}>
      <nav style={{ display: "flex", alignItems: "center", gap: 8, padding: "12px 24px", borderBottom: "1px solid #ddd" }}>
        <button onClick={() => setTab("projects")} disabled={tab === "projects"}>Projects</button>
        <button onClick={() => setTab("code")} disabled={tab === "code"}>Code Research</button>
        <button onClick={() => setTab("floorplan")} disabled={tab === "floorplan"}>Floor Plan</button>
        <button onClick={() => setTab("chat")} disabled={tab === "chat"}>Chat</button>
        <span style={{ marginLeft: "auto", fontSize: 13, color: "#555" }}>
          {activeProject ? `Active: ${activeProject.name}` : "No active project"}
        </span>
        <span style={{ fontSize: 13, color: "#888", marginLeft: 12 }}>{email}</span>
        <button onClick={logout} style={{ marginLeft: 8 }}>Log out</button>
      </nav>
      {tab === "projects" && <ProjectsPage />}
      {tab === "code" && <CodeResearchPage />}
      {tab === "floorplan" && <FloorPlanPage />}
      {tab === "chat" && <ChatPage />}
    </div>
  );
}

export default App;
