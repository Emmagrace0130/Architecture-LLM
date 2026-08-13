import { useEffect, useState } from "react";
import { AccountPage } from "./features/account/AccountPage";
import { CodeResearchPage } from "./features/code-search/CodeResearchPage";
import { ConstraintsPage } from "./features/constraints/ConstraintsPage";
import { GeneratePage } from "./features/generate/GeneratePage";
import { LoginPage } from "./features/auth/LoginPage";
import { LandingPage } from "./features/landing/LandingPage";
import { MyPlansPage } from "./features/myplans/MyPlansPage";
import { PricingPage } from "./features/pricing/PricingPage";
import { useActiveProject } from "./stores/activeProject";
import { useAuth } from "./stores/auth";
import { usePendingUnlock } from "./stores/pendingUnlock";

type Tab = "home" | "generate" | "myplans" | "pricing" | "account" | "code" | "constraints";

function App() {
  const [tab, setTab] = useState<Tab>("home");
  const [showLanding, setShowLanding] = useState(true);
  const activeProject = useActiveProject((s) => s.project);
  const token = useAuth((s) => s.token);
  const setPendingUnlock = usePendingUnlock((s) => s.set);

  // Returning from a Stripe Checkout redirect: jump straight to the plan that
  // was just paid for instead of the default tab, then strip the query
  // string so a refresh doesn't re-trigger this.
  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    const sessionId = params.get("session_id");
    const planId = params.get("plan_id");
    if (sessionId && planId) {
      setTab("generate");
      setShowLanding(false);
      setPendingUnlock(planId, sessionId);
      window.history.replaceState({}, "", window.location.pathname);
    }
  }, [setPendingUnlock]);

  if (!token) {
    if (showLanding) {
      return <LandingPage onSignIn={() => setShowLanding(false)} />;
    }
    return <LoginPage />;
  }

  return (
    <div className="app-shell">
      <nav className="app-nav">
        <span className="app-brand">BAUMHAUS</span>
        <div className="app-tabs">
          <button className="app-tab" onClick={() => setTab("home")} disabled={tab === "home"}>Home</button>
          <button className="app-tab" onClick={() => setTab("generate")} disabled={tab === "generate"}>Generate</button>
          <button className="app-tab" onClick={() => setTab("myplans")} disabled={tab === "myplans"}>My Plans</button>
          <button className="app-tab" onClick={() => setTab("pricing")} disabled={tab === "pricing"}>Pricing</button>
          <button className="app-tab" onClick={() => setTab("code")} disabled={tab === "code"}>Code Research</button>
          <button className="app-tab" onClick={() => setTab("constraints")} disabled={tab === "constraints"}>Constraints</button>
        </div>
        <div className="app-meta">
          <span>{activeProject ? `Active: ${activeProject.name}` : "No active project"}</span>
          <button className="app-tab" onClick={() => setTab("account")} disabled={tab === "account"}>Account</button>
        </div>
      </nav>
      <main className="app-main">
        {tab === "home" && <LandingPage />}
        {tab === "generate" && <GeneratePage />}
        {tab === "myplans" && <MyPlansPage onOpenInGenerate={() => setTab("generate")} />}
        {tab === "pricing" && <PricingPage />}
        {tab === "account" && <AccountPage />}
        {tab === "code" && <CodeResearchPage />}
        {tab === "constraints" && <ConstraintsPage />}
      </main>
    </div>
  );
}

export default App;
