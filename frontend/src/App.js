import React, { useEffect, useState } from "react";
import PTTIntercom from "./PTTIntercom";
import Login from "./components/Auth/Login";
import { apiClient } from "./services/apiClient";

function App() {
  const [loading, setLoading] = useState(true);
  const [authRequired, setAuthRequired] = useState(false);
  const [user, setUser] = useState(null);

  useEffect(() => {
    (async () => {
      try {
        const status = await apiClient.securityStatus();
        setAuthRequired(Boolean(status.auth_required));
        if (status.auth_required && apiClient.accessToken) {
          setUser(await apiClient.me());
        }
      } catch (err) {
        apiClient.logout();
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  if (loading) return <div style={styles.loading}>Loading intercom security…</div>;
  if (authRequired && !user) return <Login onAuthenticated={setUser} />;

  return <PTTIntercom user={user} />;
}

const styles = {
  loading: { minHeight: "100vh", display: "grid", placeItems: "center", background: "#090d16", color: "#94a3b8" },
};

export default App;
