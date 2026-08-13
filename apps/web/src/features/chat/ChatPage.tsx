import { useState } from "react";
import { sendChatQuery } from "../../api/client";
import type { ChatMessage } from "../../types/chat";

export function ChatPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSend() {
    if (!input.trim() || loading) return;

    const nextMessages: ChatMessage[] = [...messages, { role: "user", content: input }];
    setMessages(nextMessages);
    setInput("");
    setLoading(true);
    setError(null);

    try {
      const response = await sendChatQuery(nextMessages);
      setMessages([...nextMessages, { role: "assistant", content: response.content }]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="page" style={{ maxWidth: 720 }}>
      <h1>Chat</h1>
      <div className="card stack" style={{ minHeight: 340 }}>
        {messages.length === 0 && <p className="empty">Ask anything to get started.</p>}
        {messages.map((m, i) => (
          <div
            key={i}
            style={{
              alignSelf: m.role === "user" ? "flex-end" : "flex-start",
              maxWidth: "80%",
              background: m.role === "user" ? "var(--accent-bg)" : "var(--surface-muted)",
              borderRadius: "var(--radius-md)",
              padding: "8px 12px",
            }}
          >
            <div className="text-muted text-sm" style={{ marginBottom: 2, textTransform: "capitalize" }}>{m.role}</div>
            <div style={{ whiteSpace: "pre-wrap" }}>{m.content}</div>
          </div>
        ))}
        {loading && <p className="text-muted"><em>thinking…</em></p>}
        {error && <p className="banner banner-danger">{error}</p>}
      </div>
      <div className="row" style={{ marginTop: 12 }}>
        <input
          className="input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          placeholder="Ask a code question…"
        />
        <button className="btn btn-primary" onClick={handleSend} disabled={loading}>
          Send
        </button>
      </div>
    </div>
  );
}
