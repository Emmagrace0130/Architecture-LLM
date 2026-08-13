import { useAuth } from "../../stores/auth";

export function AccountPage() {
  const email = useAuth((s) => s.email);
  const logout = useAuth((s) => s.logout);

  return (
    <div className="page" style={{ maxWidth: 480 }}>
      <div className="page-header">
        <h1>Account</h1>
      </div>
      <div className="card">
        <div className="field">
          <span>Email</span>
          <strong>{email}</strong>
        </div>
        <button className="btn btn-danger" style={{ marginTop: 16 }} onClick={logout}>
          Log out
        </button>
      </div>
    </div>
  );
}
