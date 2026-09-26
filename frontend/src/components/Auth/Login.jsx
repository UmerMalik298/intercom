import React, { useState } from "react";
import { apiClient } from "../../services/apiClient";

export default function Login({ onAuthenticated }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setBusy(true);
    setError("");
    try {
      const user = await apiClient.login(email, password);
      onAuthenticated(user);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <main style={styles.page}>
      <form style={styles.card} onSubmit={submit}>
        <div style={styles.badge}>MRI</div>
        <h1 style={styles.title}>Technician sign in</h1>
        <p style={styles.copy}>Use your authorised Supabase intercom account.</p>
        <label style={styles.label}>Email</label>
        <input style={styles.input} type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <label style={styles.label}>Password</label>
        <input style={styles.input} type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        {error && <div style={styles.error}>{error}</div>}
        <button style={styles.button} disabled={busy}>{busy ? "Signing in…" : "Sign in"}</button>
      </form>
    </main>
  );
}

const styles = {
  page: { minHeight: "100vh", display: "grid", placeItems: "center", background: "#090d16", color: "#f8fafc", fontFamily: "sans-serif" },
  card: { width: 340, padding: 32, borderRadius: 12, background: "#0f172a", border: "1px solid #1e293b", display: "flex", flexDirection: "column", gap: 10 },
  badge: { width: 48, padding: "8px 0", textAlign: "center", borderRadius: 6, background: "#2563eb", fontWeight: 800 },
  title: { margin: "10px 0 0", fontSize: 24 },
  copy: { margin: "0 0 12px", color: "#94a3b8", fontSize: 14 },
  label: { color: "#cbd5e1", fontSize: 13 },
  input: { padding: 11, borderRadius: 6, border: "1px solid #334155", background: "#111827", color: "white" },
  button: { marginTop: 10, padding: 12, border: 0, borderRadius: 6, background: "#2563eb", color: "white", fontWeight: 700, cursor: "pointer" },
  error: { padding: 10, borderRadius: 6, background: "#450a0a", color: "#fecaca", fontSize: 13 },
};
