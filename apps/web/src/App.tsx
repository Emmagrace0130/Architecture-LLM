import { useState } from "react";
import { ChatPage } from "./features/chat/ChatPage";
import { CodeResearchPage } from "./features/code-search/CodeResearchPage";
import { FloorPlanPage } from "./features/floor-plan/FloorPlanPage";

type Tab = "code" | "floorplan" | "chat";

function App() {
  const [tab, setTab] = useState<Tab>("code");

  return (
    <div style={{ fontFamily: "sans-serif" }}>
      <nav style={{ display: "flex", gap: 8, padding: "12px 24px", borderBottom: "1px solid #ddd" }}>
        <button onClick={() => setTab("code")} disabled={tab === "code"}>
          Code Research
        </button>
        <button onClick={() => setTab("floorplan")} disabled={tab === "floorplan"}>
          Floor Plan
        </button>
        <button onClick={() => setTab("chat")} disabled={tab === "chat"}>
          Chat
        </button>
      </nav>
      {tab === "code" && <CodeResearchPage />}
      {tab === "floorplan" && <FloorPlanPage />}
      {tab === "chat" && <ChatPage />}
    </div>
  );
}

export default App;
