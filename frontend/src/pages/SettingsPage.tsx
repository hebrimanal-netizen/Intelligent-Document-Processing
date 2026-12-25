import { FormEvent, useEffect, useState } from "react";
import { createUser, deleteUser, fetchUsers, type AuthUser, type UserRole } from "../api/auth";
import { Banner, Card, EmptyState, PageMotion } from "../components/ui";
import { useAppState } from "../context/AppState";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export function SettingsPage() {
  const { capabilities, health, backendState, refreshBackend } = useAppState();
  const { theme, setTheme } = useTheme();
  const { user, logout } = useAuth();
  const [users, setUsers] = useState<AuthUser[]>([]);
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [role, setRole] = useState<UserRole>("user");
  const [message, setMessage] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);

  useEffect(() => {
    if (user?.role !== "admin") return;
    fetchUsers().then(setUsers).catch(() => setUsers([]));
  }, [user?.role]);

  async function onCreate(event: FormEvent) {
    event.preventDefault();
    setMessage(null);
    try {
      await createUser({ username, password, role, email: email || undefined });
      setUsername("");
      setEmail("");
      setPassword("");
      setRole("user");
      setUsers(await fetchUsers());
      setMessage("Compte créé.");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Création refusée.");
    }
  }

  async function onDelete(item: AuthUser) {
    const confirmed = window.confirm(`Supprimer le compte ${item.username} ?`);
    if (!confirmed) return;
    setMessage(null);
    setDeletingId(item.id);
    try {
      await deleteUser(item.id);
      setUsers(await fetchUsers());
      setMessage("Compte supprimé.");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Suppression refusée.");
    } finally {
      setDeletingId(null);
    }
  }

  const serviceLabel = !capabilities?.online
    ? "Service indisponible"
    : health?.status === "ok"
      ? "Service opérationnel"
      : health?.status === "degraded"
        ? "Service partiellement disponible"
        : "Service joignable";

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Paramètres</div>
        <h1>Compte et préférences</h1>
        <p>Profil, apparence, état du service et comptes. Les informations techniques restent hors de cet écran.</p>
      </div>

      <Banner tone={capabilities?.online ? "ok" : "error"} action={<button className="ghost-btn" onClick={() => void refreshBackend()}>Actualiser</button>}>
        {backendState === "loading" ? "Vérification du service…" : serviceLabel}
      </Banner>

      <div className="grid two-col">
        <Card>
          <h3>Profil</h3>
          <p>Identifiant : {user?.username || "non fourni"}</p>
          <p>E-mail : {user?.email || "non fourni"}</p>
          <p>Rôle : {user?.role === "admin" ? "Administrateur" : "Utilisateur"}</p>
          <button className="ghost-btn" onClick={() => void logout()}>Déconnexion</button>
        </Card>
        <Card>
          <h3>Apparence</h3>
          <p className="muted">Le thème choisi est conservé sur cet appareil.</p>
          <div className="row" style={{ marginTop: 12 }}>
            <button className={theme === "light" ? "primary-btn" : "ghost-btn"} onClick={() => setTheme("light")}>Thème clair</button>
            <button className={theme === "dark" ? "primary-btn" : "ghost-btn"} onClick={() => setTheme("dark")}>Thème sombre</button>
          </div>
        </Card>
        <Card>
          <h3>État du service</h3>
          <p>{serviceLabel}</p>
          <p className="muted">Base de documents : {health?.database === "ok" ? "disponible" : "à vérifier"}</p>
          <p className="muted">Stockage : {health?.storage === "ok" ? "disponible" : "à vérifier"}</p>
        </Card>
        {user?.role === "admin" ? (
          <Card>
            <h3>Comptes</h3>
            <form onSubmit={(event) => void onCreate(event)} className="stack">
              <input value={username} onChange={(event) => setUsername(event.target.value)} placeholder="Nom d'utilisateur" />
              <input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="E-mail (optionnel)" />
              <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="Mot de passe" autoComplete="new-password" />
              <select value={role} onChange={(event) => setRole(event.target.value as UserRole)}>
                <option value="user">Utilisateur</option>
                <option value="admin">Administrateur</option>
              </select>
              <button className="primary-btn" type="submit">Créer le compte</button>
            </form>
            {message ? <p className="muted">{message}</p> : null}
            {!users.length ? <EmptyState title="Aucun compte listé" detail="La liste des comptes n'a pas encore été renvoyée." /> : users.map((item) => {
              const activeAdmins = users.filter((entry) => entry.role === "admin" && entry.is_active).length;
              const lastAdmin = item.role === "admin" && item.is_active && activeAdmins <= 1;
              return (
              <div className="row" key={item.id} style={{ marginTop: 8 }}>
                <p style={{ margin: 0 }}>{item.username} · {item.role === "admin" ? "Administrateur" : "Utilisateur"} · {item.email || "sans e-mail"}</p>
                <span className="spacer" />
                <button
                  className="ghost-btn danger-btn"
                  disabled={deletingId === item.id || lastAdmin}
                  title={lastAdmin ? "Impossible de supprimer le dernier administrateur." : undefined}
                  onClick={() => void onDelete(item)}
                >
                  {deletingId === item.id ? "Suppression…" : "Supprimer"}
                </button>
              </div>
              );
            })}
          </Card>
        ) : null}
      </div>
    </PageMotion>
  );
}
