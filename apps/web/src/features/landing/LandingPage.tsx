export function LandingPage({ onSignIn }: { onSignIn?: () => void }) {
  return (
    <div className="page" style={{ maxWidth: 760, textAlign: "center", paddingTop: 64 }}>
      <h1 style={{ fontSize: 32 }}>BAUMHAUS</h1>
      <p className="text-muted" style={{ fontSize: 16, marginTop: 4 }}>
        A ChatGPT for architecture.
      </p>

      <div className="card" style={{ marginTop: 32, textAlign: "left" }}>
        <h3>What this is</h3>
        <p className="text-sm">
          BAUMHAUS turns a plain-language description of a building into a real, code-checked
          floor plan. Describe what you want — building type, size, rooms, jurisdiction — and
          get back a schematic layout, a deterministic compliance report, and (soon) a direct
          path into Revit for controlled model creation.
        </p>
      </div>

      <div className="card" style={{ textAlign: "left" }}>
        <h3>How it works</h3>
        <ul className="list-plain stack text-sm">
          <li><strong>1. Describe it.</strong> Tell the Generate tab what you're designing, in your own words.</li>
          <li><strong>2. Generate.</strong> BAUMHAUS builds a space program, an adjacency graph, and a schematic layout, and checks it against occupancy, egress, and plumbing rules.</li>
          <li><strong>3. Review.</strong> You get a watermarked plan back instantly, with the compliance findings alongside it.</li>
          <li><strong>4. Unlock.</strong> Pay a one-time $100 to remove the watermark and download a PDF of that design.</li>
        </ul>
      </div>

      <div className="card" style={{ textAlign: "left" }}>
        <h3>What it's for</h3>
        <p className="text-sm">
          Early-stage architectural design exploration — fast, code-aware first passes for
          residential and small commercial projects, before a licensed architect takes over for
          construction documents and final approval. It doesn't replace an architect's stamp; it
          replaces the blank page.
        </p>
      </div>

      <div className="card" style={{ textAlign: "left" }}>
        <h3>Contact</h3>
        <p className="text-sm">
          Questions or feedback? <a href="mailto:shq394@vols.utk.edu">shq394@vols.utk.edu</a>
        </p>
      </div>

      {onSignIn && (
        <button className="btn btn-primary" style={{ marginTop: 24, padding: "10px 28px" }} onClick={onSignIn}>
          Sign In
        </button>
      )}
    </div>
  );
}
