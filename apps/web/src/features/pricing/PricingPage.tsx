export function PricingPage() {
  return (
    <div className="page" style={{ maxWidth: 640 }}>
      <div className="page-header">
        <h1>Pricing</h1>
      </div>

      <section className="card">
        <h3>Free</h3>
        <p className="text-sm">
          Unlimited conversation with the AI. Describe your project, answer follow-up questions,
          ask for changes, and regenerate as many times as you like — every generated plan comes
          back watermarked "BAUMHAUS" with a full compliance report, at no cost.
        </p>
      </section>

      <section className="card">
        <h3>$100 — one-time, per plan</h3>
        <p className="text-sm">
          Once you've settled on a design, pay a one-time $100 to unlock that specific plan: the
          watermark-free schematic and a downloadable PDF with a title block (project name,
          square footage, bedrooms, bathrooms, stories). Nothing recurring — you only pay for the
          plan you actually want to keep.
        </p>
      </section>

      <section className="card">
        <h3>What's included either way</h3>
        <ul className="list-plain stack text-sm">
          <li>Multi-turn AI design conversation</li>
          <li>Deterministic space program, adjacency, and layout generation</li>
          <li>Occupant load, egress, and plumbing compliance checks</li>
          <li>Unlimited regeneration and design changes</li>
        </ul>
      </section>
    </div>
  );
}
