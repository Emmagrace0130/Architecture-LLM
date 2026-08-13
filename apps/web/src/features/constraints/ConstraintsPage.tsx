type Rule = { label: string; detail: string };
type Section = { title: string; rules: Rule[] };

const DESIGN_CONSTRAINTS: Section[] = [
  {
    title: "Structure & Walls",
    rules: [
      { label: "Exterior walls", detail: "2×6 framing." },
      { label: "Interior walls", detail: "2×4 framing." },
      { label: "Drawing", detail: "Draw to scale." },
    ],
  },
  {
    title: "Doors & Egress",
    rules: [
      { label: "Exterior exit doors", detail: "At least one required; typical is front and back." },
      { label: "Entry doors", detail: "36 inches." },
      { label: "Interior doors", detail: "Generally 4 inches off an adjacent wall unless required otherwise." },
    ],
  },
  {
    title: "Required Rooms",
    rules: [
      { label: "Always required", detail: "Kitchen, living room, laundry." },
      { label: "Per user input", detail: "Bedrooms and bathrooms." },
      { label: "Everything else", detail: "Optional." },
    ],
  },
  {
    title: "Bedrooms",
    rules: [
      { label: "Minimum size", detail: "100 square feet." },
      { label: "Small", detail: "10 × 10." },
      { label: "Medium", detail: "12 × 12." },
      { label: "Required features", detail: "Each bedroom has a closet and an egress window." },
      { label: "Bedroom doors", detail: "Typically 2'8\"." },
      { label: "Closets", detail: "Minimum 2' deep × 2'6\" wide; reach-in or walk-in." },
    ],
  },
  {
    title: "Bathrooms",
    rules: [
      { label: "Full bath minimum", detail: "90\" × 5' with a 30\" vanity, toilet, and 30\" tub or shower." },
      { label: "Bath doors", detail: "Typically 2'6\"." },
    ],
  },
  {
    title: "Laundry",
    rules: [
      { label: "Configuration", detail: "Closet or dedicated room, with stacked or side-by-side machines." },
    ],
  },
  {
    title: "Kitchen",
    rules: [
      { label: "Minimum appliances", detail: "30\" range, 24\" dishwasher, 36\" sink base, 36\" fridge." },
      { label: "Layout", detail: "Favor the work triangle; 24\" counter depth; 36\" clear between counters and islands." },
      { label: "Islands", detail: "About 36\" deep; can include plumbing." },
    ],
  },
  {
    title: "Living & Dining",
    rules: [
      { label: "Living room", detail: "Directly adjacent to the kitchen; open concept preferred." },
      { label: "Dining", detail: "Required unless there's adequate island or peninsula seating." },
      { label: "Dining placement", detail: "Adjacent to kitchen, open or separated." },
    ],
  },
  {
    title: "Circulation",
    rules: [
      { label: "Hallway width", detail: "Minimum 36\", 42\" preferred." },
      { label: "Corridors", detail: "Minimize long corridors." },
    ],
  },
  {
    title: "Outdoor Access",
    rules: [
      { label: "Balcony / deck", detail: "Primary access from a public space — living or kitchen." },
      { label: "Primary bedroom", detail: "Its own access, if there are multiple bedrooms." },
    ],
  },
  {
    title: "Mechanical",
    rules: [
      { label: "Mechanical closet", detail: "Minimum 2'6\" × 2'6\", if used; otherwise attic or packaged unit." },
    ],
  },
  {
    title: "Stairs",
    rules: [
      { label: "Tread", detail: "11\" typical." },
      { label: "Riser", detail: "Maximum 7¾\", based on floor-to-floor height." },
    ],
  },
  {
    title: "Design Priorities",
    rules: [
      { label: "Circulation", detail: "Prioritize efficient circulation and functional adjacencies." },
      { label: "Zoning", detail: "Group public and private zones." },
      { label: "Furniture", detail: "Ensure furniture fit." },
      { label: "Specialty rooms", detail: "Per user request." },
      { label: "Scoring", detail: "Treat these as prioritized constraints — hard rules, defaults, and heuristics — for layout scoring." },
    ],
  },
];

type Source = { label: string; url: string };
type RefSection = { title: string; body: string; sources: Source[] };

const REGULATORY_REFERENCE: RefSection[] = [
  {
    title: "Tennessee state minimum code",
    body: "Tennessee has adopted the 2018 International Residential Code (IRC) and 2018 IECC for one- and two-family dwellings statewide (effective July 16, 2020), administered by the TN Department of Commerce & Insurance / State Fire Marshal's Office. Local jurisdictions may adopt their own code editions or amendments, provided they meet or exceed the state minimum and are certified as adequately enforced.",
    sources: [
      { label: "TN Dept. of Commerce & Insurance — Residential Codes", url: "https://www.tn.gov/commerce/tfaca/codes-program/residential-codes.html" },
      { label: "UpCodes — Tennessee Building Codes", url: "https://up.codes/codes/tennessee" },
    ],
  },
  {
    title: "City of Knoxville — adopted codes",
    body: "The City of Knoxville reviews and approves plans against the 2024 International Building Code and 2024 International Residential Code (newer than the state minimum). Residential occupancy standards separately require at least 150 square feet of floor space per occupant in a dwelling unit.",
    sources: [
      { label: "City of Knoxville — Current Codes", url: "https://www.knoxvilletn.gov/government/city_departments_offices/plans_review_inspections/current_codes" },
      { label: "City of Knoxville — Zoning Ordinance & Inquiries", url: "https://www.knoxvilletn.gov/government/city_departments_offices/plans_review_inspections/zoning_ordinance___inquiries" },
    ],
  },
  {
    title: "City of Knoxville — residential zoning setbacks",
    body: "For single-family, two-family, and townhouse dwellings fronting common open space, the minimum front setback is 10 feet and the minimum interior side setback is 5 feet. Exact requirements vary by the parcel's assigned base zoning district (Article 4, Residential Neighborhood Districts).",
    sources: [
      { label: "Knoxville Zoning Ordinance — Article 4, Residential Neighborhood Districts", url: "https://cdnsm5-hosted.civiclive.com/UserFiles/Servers/Server_109478/File/PlansReviewsInspections/Codes/NewZoningOrdinance_Article4.pdf" },
      { label: "Municode — City of Knoxville Code of Ordinances, Article 4", url: "https://library.municode.com/tn/knoxville/codes/code_of_ordinances?nodeId=APXBZOCO_ART4RENEDI" },
    ],
  },
  {
    title: "Knox County (unincorporated) — zoning setbacks",
    body: "Under the current Knox County Zoning Ordinance, typical residential-district setbacks are: Agricultural (A) and Conservation (C) districts — 50 ft front/rear, 20 ft side; Rural Residential (R) — 30 ft front/rear, 10 ft side. Knox County's zoning ordinance predates most modern revisions and is undergoing a comprehensive rewrite expected around 2026 — confirm current figures with Knoxville-Knox County Planning before relying on them.",
    sources: [
      { label: "Knox County Zoning Ordinance (full text)", url: "https://knoxplanning.org/resources/zoning/ordinances/county/2023-08-28.pdf" },
      { label: "Knox County Zoning District Summary Requirements", url: "https://archive.knoxplanning.org/tdr/pdfs/county_zoning_summary.pdf" },
    ],
  },
  {
    title: "Accessory dwelling units (ADU) — Knoxville",
    body: "The City of Knoxville permits one internal, attached, or detached ADU by right per single-family dwelling. Detached ADUs are capped at 750 sq ft; attached ADUs at 40% of the primary dwelling's floor area. Setbacks are 5 ft side and 5 ft rear. Either the primary dwelling or the ADU must be owner-occupied. Knox County (unincorporated) is more restrictive — garage apartments above a detached garage are the typical allowed form today.",
    sources: [
      { label: "PropertyZoned — ADU rules in Knoxville, TN", url: "https://www.propertyzoned.com/can-i-build/adu/tennessee/knoxville" },
      { label: "Steadily — ADU Housing Laws in Knoxville", url: "https://www.steadily.com/blog/adu-laws-regulations-knoxville" },
    ],
  },
  {
    title: "IRC — egress windows (bedrooms)",
    body: "Every sleeping room (and basements/habitable attics) must have at least one operable emergency escape and rescue opening. Where a basement contains a sleeping room, that room needs its own opening — minimum clear opening of 5.7 sq ft, with a sill height no more than 44 inches above the floor.",
    sources: [
      { label: "Building Code Trainer — Egress Window Requirements", url: "https://buildingcodetrainer.com/egress-window-requirements/" },
      { label: "Window Well Experts — IRC Egress Codes", url: "https://windowwellexperts.com/egress-codes/" },
    ],
  },
  {
    title: "IRC — stairs",
    body: "Residential stairs require a minimum clear width of 36 inches, a maximum riser height of 7¾ inches, a minimum tread depth of 10 inches, and a minimum headroom of 6'8\". (This project's 11\" typical tread is a comfort default above the 10\" code minimum.)",
    sources: [
      { label: "Building Code Blog — Stairway Code Requirements", url: "https://www.buildingcode.blog/blog/stairwaycoderequirements" },
    ],
  },
];

export function ConstraintsPage() {
  return (
    <div className="page">
      <div className="page-header">
        <h1>Design Constraints</h1>
      </div>
      <p className="text-muted text-sm" style={{ marginBottom: 16 }}>
        Prioritized rules, defaults, and heuristics used for floor-plan generation and layout scoring.
      </p>

      {DESIGN_CONSTRAINTS.map((section) => (
        <section className="card" key={section.title}>
          <h3>{section.title}</h3>
          <ul className="list-plain stack">
            {section.rules.map((rule) => (
              <li key={rule.label} className="text-sm">
                <strong>{rule.label}:</strong> {rule.detail}
              </li>
            ))}
          </ul>
        </section>
      ))}

      <div className="page-header" style={{ marginTop: 32 }}>
        <h1>Regulatory Reference</h1>
      </div>
      <p className="text-muted text-sm" style={{ marginBottom: 16 }}>
        General background on Tennessee, Knox County, and City of Knoxville building and zoning
        regulations. This is informational, not a substitute for the Code Research tab's cited
        answers or for confirming current requirements with Knoxville-Knox County Planning /
        Plans Review and Inspections before finalizing a design.
      </p>

      {REGULATORY_REFERENCE.map((section) => (
        <section className="card" key={section.title}>
          <h3>{section.title}</h3>
          <p className="text-sm">{section.body}</p>
          <div className="text-muted text-sm" style={{ marginTop: 8 }}>
            Sources:{" "}
            {section.sources.map((s, i) => (
              <span key={s.url}>
                {i > 0 && " · "}
                <a href={s.url} target="_blank" rel="noreferrer">{s.label}</a>
              </span>
            ))}
          </div>
        </section>
      ))}
    </div>
  );
}
