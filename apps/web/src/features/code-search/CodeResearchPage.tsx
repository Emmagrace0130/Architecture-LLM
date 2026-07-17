import { useState } from "react";
import { askCodeQuestion } from "../../api/client";
import type { CodeAnswerResponse, RetrievedPassage } from "../../types/code";

export function CodeResearchPage() {
  const [query, setQuery] = useState("");
  const [jurisdiction, setJurisdiction] = useState("");
  const [result, setResult] = useState<CodeAnswerResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [drawer, setDrawer] = useState<RetrievedPassage | null>(null);

  async function handleAsk() {
    if (!query.trim() || loading) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      setResult(await askCodeQuestion(query, { jurisdiction: jurisdiction.trim() }));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Unknown error");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ display: "flex", gap: 16, maxWidth: 1100, margin: "2rem auto", fontFamily: "sans-serif" }}>
      <div style={{ flex: 1 }}>
        <h1>Code Research</h1>
        <div style={{ display: "flex", gap: 8, marginBottom: 8 }}>
          <input
            value={jurisdiction}
            onChange={(e) => setJurisdiction(e.target.value)}
            placeholder="Jurisdiction (e.g. Tennessee)"
            style={{ width: 220, padding: 8 }}
          />
        </div>
        <div style={{ display: "flex", gap: 8 }}>
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAsk()}
            placeholder="Ask a building-code question…"
            style={{ flex: 1, padding: 8 }}
          />
          <button onClick={handleAsk} disabled={loading}>
            {loading ? "…" : "Ask"}
          </button>
        </div>

        {error && <p style={{ color: "red" }}>{error}</p>}

        {result && (
          <div style={{ marginTop: 16 }}>
            <div style={{ border: "1px solid #ccc", borderRadius: 8, padding: 16, whiteSpace: "pre-wrap" }}>
              {result.answer}
            </div>

            {result.missing_information.length > 0 && (
              <p style={{ color: "#a60" }}>
                Missing: {result.missing_information.join("; ")}
              </p>
            )}

            <h3>Sources ({result.passages.length})</h3>
            <ul style={{ listStyle: "none", padding: 0 }}>
              {result.passages.map((p, i) => (
                <li key={i} style={{ marginBottom: 6 }}>
                  <button
                    onClick={() => setDrawer(p)}
                    style={{ textAlign: "left", cursor: "pointer", width: "100%", padding: 8 }}
                  >
                    <strong>
                      {p.chunk.code_family} {p.chunk.code_edition} § {p.chunk.section}
                    </strong>{" "}
                    — {p.chunk.title}{" "}
                    <span style={{ color: "#888" }}>(score {p.score.toFixed(3)})</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {drawer && (
        <aside style={{ width: 380, border: "1px solid #ccc", borderRadius: 8, padding: 16, height: "fit-content" }}>
          <div style={{ display: "flex", justifyContent: "space-between" }}>
            <h3 style={{ margin: 0 }}>
              § {drawer.chunk.section}
            </h3>
            <button onClick={() => setDrawer(null)}>×</button>
          </div>
          <p style={{ color: "#666", fontSize: 13 }}>
            {drawer.chunk.code_family} {drawer.chunk.code_edition} · {drawer.chunk.jurisdiction} ·{" "}
            {drawer.chunk.authority} · status: {drawer.chunk.status}
            {drawer.chunk.effective_date ? ` · effective ${drawer.chunk.effective_date}` : ""}
          </p>
          <p style={{ whiteSpace: "pre-wrap", fontSize: 14 }}>{drawer.chunk.content}</p>
          {drawer.chunk.references.length > 0 && (
            <p style={{ fontSize: 13, color: "#666" }}>
              References: {drawer.chunk.references.join(", ")}
            </p>
          )}
          <p style={{ fontSize: 12, color: "#999" }}>doc: {drawer.chunk.document_id}</p>
        </aside>
      )}
    </div>
  );
}
