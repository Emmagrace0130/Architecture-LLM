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
    <div className="page-split">
      <div className="page-main">
        <h1>Code Research</h1>
        <div className="row" style={{ marginBottom: 8 }}>
          <input
            className="input"
            value={jurisdiction}
            onChange={(e) => setJurisdiction(e.target.value)}
            placeholder="Jurisdiction (e.g. Tennessee)"
            style={{ width: 220 }}
          />
        </div>
        <div className="row">
          <input
            className="input"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAsk()}
            placeholder="Ask a building-code question…"
          />
          <button className="btn btn-primary" onClick={handleAsk} disabled={loading}>
            {loading ? "…" : "Ask"}
          </button>
        </div>

        {error && <p className="banner banner-danger" style={{ marginTop: 12 }}>{error}</p>}

        {result && (
          <div style={{ marginTop: 16 }}>
            <div className="card" style={{ whiteSpace: "pre-wrap" }}>
              {result.answer}
            </div>

            {result.missing_information.length > 0 && (
              <p className="banner banner-warning" style={{ marginTop: 12 }}>
                Missing: {result.missing_information.join("; ")}
              </p>
            )}

            <h3 style={{ marginTop: 16 }}>Sources ({result.passages.length})</h3>
            <ul className="list-plain stack">
              {result.passages.map((p, i) => (
                <li key={i}>
                  <button
                    onClick={() => setDrawer(p)}
                    className="card"
                    style={{ textAlign: "left", cursor: "pointer", width: "100%" }}
                  >
                    <strong>
                      {p.chunk.code_family} {p.chunk.code_edition} § {p.chunk.section}
                    </strong>{" "}
                    — {p.chunk.title}{" "}
                    <span className="text-muted text-sm">(score {p.score.toFixed(3)})</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}
      </div>

      {drawer && (
        <aside className="card" style={{ width: 380, flexShrink: 0 }}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <h3>§ {drawer.chunk.section}</h3>
            <button className="btn btn-ghost btn-sm" onClick={() => setDrawer(null)}>×</button>
          </div>
          <p className="text-muted text-sm">
            {drawer.chunk.code_family} {drawer.chunk.code_edition} · {drawer.chunk.jurisdiction} ·{" "}
            {drawer.chunk.authority} · status: {drawer.chunk.status}
            {drawer.chunk.effective_date ? ` · effective ${drawer.chunk.effective_date}` : ""}
          </p>
          <p className="text-sm" style={{ whiteSpace: "pre-wrap", marginTop: 8 }}>{drawer.chunk.content}</p>
          {drawer.chunk.references.length > 0 && (
            <p className="text-muted text-sm" style={{ marginTop: 8 }}>
              References: {drawer.chunk.references.join(", ")}
            </p>
          )}
          <p className="text-muted" style={{ fontSize: 12, marginTop: 8 }}>doc: {drawer.chunk.document_id}</p>
        </aside>
      )}
    </div>
  );
}
