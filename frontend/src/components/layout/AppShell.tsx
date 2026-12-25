import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { motion, useReducedMotion } from "framer-motion";
import { useEffect, useMemo, useState } from "react";
import { Icons } from "../icons";
import { ToastStack } from "../ui";
import { useAppState, useVisibleDocuments } from "../../context/AppState";
import { useTheme } from "../../context/ThemeContext";
import { useAuth } from "../../context/AuthContext";
import { categoryLabel } from "../../lib/format";

const LINKS = [
  { to: "/", label: "Tableau de bord", icon: Icons.dashboard },
  { to: "/documents", label: "Documents", icon: Icons.documents },
  { to: "/import", label: "Importation", icon: Icons.upload },
  { to: "/classification", label: "Classification IA", icon: Icons.classification },
  { to: "/extraction", label: "Extraction intelligente", icon: Icons.extraction },
  { to: "/validation", label: "Validation humaine", icon: Icons.validation },
  { to: "/automatisation", label: "Automatisation", icon: Icons.automation },
  { to: "/archives", label: "Archives", icon: Icons.archive },
  { to: "/analytics", label: "Analyses et statistiques", icon: Icons.analytics },
  { to: "/settings", label: "Paramètres", icon: Icons.settings },
];

export function AppShell() {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [query, setQuery] = useState("");
  const { capabilities, backendState, health, refreshBackend } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const location = useLocation();
  const reduce = useReducedMotion();
  const { theme, toggleTheme } = useTheme();
  const { user, logout } = useAuth();
  const nextThemeLabel = theme === "dark" ? "Passer en mode clair" : "Passer en mode sombre";

  useEffect(() => {
    window.scrollTo(0, 0);
    document.querySelector(".main")?.scrollTo(0, 0);
  }, [location.pathname]);

  const matches = useMemo(() => {
    const needle = query.trim().toLowerCase();
    if (!needle) return [];
    return documents
      .filter((item) => item.sourceName.toLowerCase().includes(needle) || item.category.toLowerCase().includes(needle) || categoryLabel(item.category).toLowerCase().includes(needle))
      .slice(0, 6);
  }, [documents, query]);

  return (
    <div className={`app-shell ${collapsed ? "collapsed" : ""}`}>
      <aside className={`sidebar ${mobileOpen ? "open" : ""}`}>
        <div className="brand">
          <div className="brand-mark">ID</div>
          {!collapsed || mobileOpen ? (
            <div>
              <strong>IDP</strong>
              <small>Traitement documentaire</small>
            </div>
          ) : null}
        </div>
        <nav className="nav" aria-label="Navigation principale">
          {LINKS.map((link) => (
            <NavLink
              key={link.to}
              to={link.to}
              end={link.to === "/"}
              className={({ isActive }: { isActive: boolean }) => (isActive ? "active" : "")}
              onClick={() => setMobileOpen(false)}
              title={link.label}
            >
              {({ isActive }: { isActive: boolean }) => (
                <>
                  {isActive ? (
                    <motion.span
                      layoutId={reduce ? undefined : "nav-active"}
                      className="nav-active"
                      transition={{ type: "spring", stiffness: 380, damping: 32 }}
                    />
                  ) : null}
                  <link.icon />
                  {!collapsed || mobileOpen ? <span>{link.label}</span> : null}
                </>
              )}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-foot">
          {backendState === "loading"
            ? "Connexion au serveur…"
            : capabilities?.online
              ? health?.status === "ok"
                ? "Service opérationnel"
                : health?.status === "degraded"
                  ? "Service partiellement disponible"
                  : "Service joignable"
              : "Service indisponible. Aucune donnée n'est inventée."}
        </div>
      </aside>

      <div className="main">
        <header className="topbar">
          <button className="icon-btn mobile-only" onClick={() => setMobileOpen((value) => !value)} aria-label="Ouvrir le menu">
            <Icons.menu />
          </button>
          <button className="icon-btn desktop-only" onClick={() => setCollapsed((value) => !value)} aria-label="Réduire la barre latérale">
            <Icons.menu />
          </button>
          <label className="search">
            <Icons.search />
            <input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Rechercher un document…" />
          </label>
          <button className="icon-btn" onClick={() => void refreshBackend()} aria-label="Actualiser la connexion au serveur">
            <Icons.refresh />
          </button>
          <button
            className="icon-btn theme-toggle"
            onClick={toggleTheme}
            aria-label={nextThemeLabel}
            title={nextThemeLabel}
            aria-pressed={theme === "light"}
          >
            {theme === "dark" ? <Icons.sun /> : <Icons.moon />}
            <span className="theme-label">{theme === "dark" ? "Clair" : "Sombre"}</span>
          </button>
          <div className="soft-btn">{user ? `${user.username} · ${user.role === "admin" ? "Administrateur" : "Utilisateur"}` : "IDP"}</div>
          <button className="ghost-btn" onClick={() => void logout()}>Déconnexion</button>
        </header>

        {matches.length ? (
          <motion.div className="search-results" initial={reduce ? false : { opacity: 0 }} animate={{ opacity: 1 }}>
            {matches.map((item) => (
              <button
                key={item.id}
                onClick={() => {
                  setQuery("");
                  navigate(`/documents/${item.id}`);
                }}
              >
                <span>{item.sourceName}</span>
                <span className="muted">{categoryLabel(item.category)}</span>
              </button>
            ))}
          </motion.div>
        ) : null}

        <motion.div
          key={location.pathname}
          initial={reduce ? false : { opacity: 0, y: 8 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.22 }}
        >
          <Outlet />
        </motion.div>
      </div>
      {mobileOpen ? <button className="sidebar-backdrop" aria-label="Fermer le menu" onClick={() => setMobileOpen(false)} /> : null}
      <ToastStack />
    </div>
  );
}
