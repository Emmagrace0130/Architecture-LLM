import type { ComplianceReport } from "../../types/compliance";

const STATUS_CLASS: Record<string, string> = {
  pass: "badge-pass",
  fail: "badge-fail",
  warning: "badge-warning",
  info: "badge-info",
  not_evaluated: "badge-not_evaluated",
};

const STATUS_BORDER: Record<string, string> = {
  pass: "var(--success)",
  fail: "var(--danger)",
  warning: "var(--warning)",
  info: "var(--info)",
  not_evaluated: "var(--text-muted)",
};

export function ComplianceReportView({ report }: { report: ComplianceReport }) {
  return (
    <div>
      <p className="text-sm text-muted">
        Occupancy <strong style={{ color: "var(--text-h)" }}>{report.occupancy_group}</strong> · total occupant load{" "}
        <strong style={{ color: "var(--text-h)" }}>{report.total_occupant_load}</strong> ·{" "}
        {Object.entries(report.summary)
          .map(([k, v]) => `${v} ${k}`)
          .join(" · ")}
      </p>

      <h4 style={{ marginTop: 16 }}>Findings</h4>
      <ul className="list-plain stack">
        {report.findings.map((f) => (
          <li key={f.id} style={{ borderLeft: `3px solid ${STATUS_BORDER[f.status] ?? "var(--text-muted)"}`, paddingLeft: 10 }}>
            <div className="row">
              <span className={`badge ${STATUS_CLASS[f.status] ?? "badge-info"}`}>{f.status}</span>
              <strong>{f.title}</strong>
            </div>
            <div className="text-sm">{f.detail}</div>
            {f.reference && (
              <div className="text-muted" style={{ fontSize: 12 }}>
                {f.reference.code_family} § {f.reference.section} — {f.reference.description}
              </div>
            )}
          </li>
        ))}
      </ul>

      <details style={{ marginTop: 12 }}>
        <summary style={{ cursor: "pointer" }}>Occupant-load breakdown</summary>
        <table className="table" style={{ marginTop: 8 }}>
          <thead>
            <tr>
              <th>Space</th><th>Area (sf)</th><th>Factor</th><th>Occupants</th>
            </tr>
          </thead>
          <tbody>
            {report.occupant_load_breakdown.map((i) => (
              <tr key={i.program_id}>
                <td>{i.name}</td>
                <td>{i.area_sf}</td>
                <td>{i.factor_sf_per_occupant || "—"} ({i.factor_key})</td>
                <td>{i.occupant_load}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </details>

      {report.not_evaluated.length > 0 && (
        <details style={{ marginTop: 8 }}>
          <summary style={{ cursor: "pointer" }}>Not evaluated ({report.not_evaluated.length})</summary>
          <ul className="text-sm text-muted">
            {report.not_evaluated.map((n, i) => <li key={i}>{n}</li>)}
          </ul>
        </details>
      )}

      <div className="text-muted" style={{ marginTop: 12, fontSize: 12 }}>
        {report.disclaimers.map((d, i) => <div key={i}>⚠ {d}</div>)}
      </div>
    </div>
  );
}
