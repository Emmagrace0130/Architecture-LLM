import type { ComplianceReport } from "../../types/compliance";

const STATUS_COLOR: Record<string, string> = {
  pass: "#137333",
  fail: "#b00020",
  warning: "#a66300",
  info: "#555",
  not_evaluated: "#888",
};

export function ComplianceReportView({ report }: { report: ComplianceReport }) {
  return (
    <div>
      <p style={{ fontSize: 14, color: "#555" }}>
        Occupancy <strong>{report.occupancy_group}</strong> · total occupant load{" "}
        <strong>{report.total_occupant_load}</strong> ·{" "}
        {Object.entries(report.summary)
          .map(([k, v]) => `${v} ${k}`)
          .join(" · ")}
      </p>

      <h4>Findings</h4>
      <ul style={{ listStyle: "none", padding: 0 }}>
        {report.findings.map((f) => (
          <li key={f.id} style={{ marginBottom: 8, borderLeft: `3px solid ${STATUS_COLOR[f.status] ?? "#999"}`, paddingLeft: 8 }}>
            <div>
              <span style={{ color: STATUS_COLOR[f.status] ?? "#999", fontWeight: 600, textTransform: "uppercase", fontSize: 11 }}>
                {f.status}
              </span>{" "}
              <strong>{f.title}</strong>
            </div>
            <div style={{ fontSize: 13, color: "#444" }}>{f.detail}</div>
            {f.reference && (
              <div style={{ fontSize: 12, color: "#888" }}>
                {f.reference.code_family} § {f.reference.section} — {f.reference.description}
              </div>
            )}
          </li>
        ))}
      </ul>

      <details>
        <summary style={{ cursor: "pointer" }}>Occupant-load breakdown</summary>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13, marginTop: 8 }}>
          <thead>
            <tr style={{ textAlign: "left", borderBottom: "1px solid #ccc" }}>
              <th>Space</th><th>Area (sf)</th><th>Factor</th><th>Occupants</th>
            </tr>
          </thead>
          <tbody>
            {report.occupant_load_breakdown.map((i) => (
              <tr key={i.program_id} style={{ borderBottom: "1px solid #f0f0f0" }}>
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
          <ul style={{ fontSize: 13, color: "#666" }}>
            {report.not_evaluated.map((n, i) => <li key={i}>{n}</li>)}
          </ul>
        </details>
      )}

      <div style={{ marginTop: 12, fontSize: 12, color: "#999" }}>
        {report.disclaimers.map((d, i) => <div key={i}>⚠ {d}</div>)}
      </div>
    </div>
  );
}
