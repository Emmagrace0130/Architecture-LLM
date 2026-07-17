import { useState } from "react";
import { ChatPage } from "./features/chat/ChatPage";
import { CodeResearchPage } from "./features/code-search/CodeResearchPage";

type Tab = "code" | "chat";

function App() {
  const [tab, setTab] = useState<Tab>("code");

  return (
    <div style={{ fontFamily: "sans-serif" }}>
      <nav style={{ display: "flex", gap: 8, padding: "12px 24px", borderBottom: "1px solid #ddd" }}>
        <button onClick={() => setTab("code")} disabled={tab === "code"}>
          Code Research
        </button>
        <button onClick={() => setTab("chat")} disabled={tab === "chat"}>
          Chat
        </button>
      </nav>
      {tab === "code" ? <CodeResearchPage /> : <ChatPage />}
    </div>
  );
}

export default App;
