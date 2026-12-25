import { FormEvent, useState } from "react";
import { motion, useReducedMotion } from "framer-motion";
import { ApiError } from "../api/client";
import { Icons } from "../components/icons";
import { useAuth } from "../context/AuthContext";
import { useTheme } from "../context/ThemeContext";

export function LoginPage() {
  const { login, authAvailable } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const reduce = useReducedMotion();
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");
  const [visible, setVisible] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function onSubmit(event: FormEvent) {
    event.preventDefault();
    setError(null);
    if (!identifier.trim() || !password) {
      setError("Saisissez votre e-mail ou nom d'utilisateur, ainsi que votre mot de passe.");
      return;
    }
    setBusy(true);
    try {
      await login(identifier.trim(), password);
    } catch (err) {
      if (err instanceof ApiError && err.status === 404) {
        setError("Le serveur en cours n'expose pas encore l'authentification. Un rechargement de l'API est nécessaire.");
      } else {
        setError(err instanceof Error ? err.message : "La connexion a échoué.");
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-screen">
      <motion.form
        className="login-card"
        onSubmit={(event) => void onSubmit(event)}
        initial={reduce ? false : { opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.28 }}
      >
        <div className="row" style={{ marginBottom: 18 }}>
          <div className="brand-mark">ID</div>
          <div>
            <strong>IDP</strong>
            <div className="muted">Traitement documentaire</div>
          </div>
          <span className="spacer" />
          <button type="button" className="icon-btn" onClick={toggleTheme} aria-label={theme === "dark" ? "Passer en mode clair" : "Passer en mode sombre"}>
            {theme === "dark" ? <Icons.sun /> : <Icons.moon />}
          </button>
        </div>
        <div className="kicker">Accès sécurisé</div>
        <h1>Connexion</h1>
        <p className="muted">Identifiez-vous pour accéder aux documents, à la validation et aux statistiques.</p>

        {authAvailable === false ? (
          <p className="login-error">Le serveur en cours n'a pas encore chargé les routes d'authentification.</p>
        ) : null}

        <label className="login-field">
          <span>E-mail ou nom d'utilisateur</span>
          <input
            value={identifier}
            onChange={(event) => setIdentifier(event.target.value)}
            autoComplete="username"
            autoFocus
          />
        </label>
        <label className="login-field">
          <span>Mot de passe</span>
          <div className="password-row">
            <input
              type={visible ? "text" : "password"}
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete="current-password"
            />
            <button type="button" className="ghost-btn" onClick={() => setVisible((value) => !value)}>
              {visible ? "Masquer" : "Afficher"}
            </button>
          </div>
        </label>
        {error ? <p className="login-error">{error}</p> : null}
        <button className="primary-btn" type="submit" disabled={busy} style={{ width: "100%", marginTop: 8 }}>
          {busy ? "Connexion…" : "Se connecter"}
        </button>
      </motion.form>
    </div>
  );
}
