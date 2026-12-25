import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  acknowledgeNotification,
  fetchNotifications,
  fetchWorkflowSummary,
  runProcessedWorkflows,
  type NotificationItem,
  type WorkflowSummary,
} from "../api/workflows";
import { Banner, Card, EmptyState, PageMotion, Pagination, Skeleton, StatCard } from "../components/ui";
import { useAppState } from "../context/AppState";
import { useAuth } from "../context/AuthContext";
import { categoryLabel, formatDate, notificationKindLabel } from "../lib/format";
import { publicNotice } from "../lib/publicMessage";
import { repairText } from "../lib/text";

export function AutomationPage() {
  const { capabilities, pushToast } = useAppState();
  const { user } = useAuth();
  const online = Boolean(capabilities?.online);
  const [summary, setSummary] = useState<WorkflowSummary | null>(null);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const pageSize = 8;

  async function reload() {
    if (!online) {
      setLoading(false);
      setError("Le service est injoignable.");
      return;
    }
    setLoading(true);
    try {
      const [nextSummary, notes] = await Promise.all([fetchWorkflowSummary(), fetchNotifications(true)]);
      setSummary(nextSummary);
      setNotifications(notes.items ?? []);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Impossible de lire les workflows.");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void reload();
  }, [online]);

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return notifications.filter((item) => {
      if (!needle) return true;
      return `${item.title || ""} ${item.detail || ""} ${item.kind || ""}`.toLowerCase().includes(needle);
    });
  }, [notifications, query]);
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  async function ack(id: string) {
    try {
      await acknowledgeNotification(id);
      pushToast({ tone: "ok", title: "Notification accusée" });
      await reload();
    } catch (err) {
      pushToast({ tone: "bad", title: "Accusé refusé", detail: err instanceof Error ? err.message : "Erreur serveur" });
    }
  }

  async function runAll() {
    const confirmed = window.confirm("Exécuter les workflows sur les documents déjà traités ?");
    if (!confirmed) return;
    setBusy(true);
    try {
      await runProcessedWorkflows();
      pushToast({ tone: "ok", title: "Workflows exécutés" });
      await reload();
    } catch (err) {
      pushToast({ tone: "bad", title: "Exécution refusée", detail: err instanceof Error ? err.message : "Erreur serveur" });
    } finally {
      setBusy(false);
    }
  }

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Automatisation</div>
        <h1>Workflows, signalements et notifications</h1>
        <p>Suivi des validations, signalements et notifications. Les chiffres viennent uniquement du serveur.</p>
      </div>

      {error ? <Banner tone="error" action={<button className="ghost-btn" onClick={() => void reload()}>Réessayer</button>}>{error}</Banner> : null}

      {loading ? (
        <div className="grid stats-grid"><Skeleton height={88} /><Skeleton height={88} /><Skeleton height={88} /></div>
      ) : (
        <div className="grid stats-grid">
          <StatCard label="Archivés" value={summary?.archived == null ? "—" : String(summary.archived)} />
          <StatCard label="Signalés" value={summary?.signaled == null ? "—" : String(summary.signaled)} />
          <StatCard label="À vérifier" value={summary?.pending_review == null ? "—" : String(summary.pending_review)} />
          <StatCard label="Notifications non lues" value={summary?.unread_notifications == null ? "—" : String(summary.unread_notifications)} />
        </div>
      )}

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <Card>
          <h3>Exécution</h3>
          <p className="muted">Dernière mise à jour : {formatDate(summary?.generated_at)}</p>
          <div className="row" style={{ marginTop: 12 }}>
            {user?.role === "admin" ? (
              <button className="primary-btn" disabled={busy || !online} onClick={() => void runAll()}>
                {busy ? "Exécution en cours…" : "Exécuter les workflows traités"}
              </button>
            ) : (
              <p className="muted">L'exécution groupée des workflows est réservée aux administrateurs.</p>
            )}
            <button className="ghost-btn" onClick={() => void reload()}>Actualiser</button>
          </div>
        </Card>
        <Card>
          <h3>Répartition workflow</h3>
          {summary?.by_category ? (
            Object.entries(summary.by_category).map(([key, value]) => (
              <p key={key}>{categoryLabel(key)} : <strong>{value}</strong></p>
            ))
          ) : (
            <EmptyState title="Répartition indisponible" detail="Le serveur n'a pas fourni la répartition par catégorie." />
          )}
        </Card>
      </div>

      <div style={{ marginTop: 16 }}>
        <Card>
          <div className="row">
            <h3>Notifications</h3>
            <span className="spacer" />
            <input className="filters" style={{ border: "1px solid var(--line)", borderRadius: 10, padding: "8px 10px", background: "var(--bg-elev)", color: "var(--text)" }} value={query} onChange={(event) => { setQuery(event.target.value); setPage(1); }} placeholder="Filtrer les notifications…" />
          </div>
          {!slice.length ? (
            <EmptyState title="Aucune notification" detail="La liste reste vide tant que le serveur n'a rien renvoyé." />
          ) : (
            slice.map((item) => (
              <div className="notice-item" key={item.id}>
                <div className="row">
                  <strong>{repairText(item.title) || "Notification"}</strong>
                  <span className="badge neutral">{notificationKindLabel(item.kind)}</span>
                  {item.acknowledged ? <span className="badge ok">Lue</span> : <span className="badge warn">Non lue</span>}
                  <span className="spacer" />
                  {item.document_id ? <Link className="ghost-btn" to={`/documents/${item.document_id}`}>Document</Link> : null}
                  {!item.acknowledged ? <button className="ghost-btn" onClick={() => void ack(item.id)}>Marquer comme lue</button> : null}
                </div>
                <div className="muted">{publicNotice(repairText(item.detail)) || "Sans détail"} · {formatDate(item.created_at)}</div>
              </div>
            ))
          )}
          <Pagination page={safePage} pages={pages} total={filtered.length} onPage={setPage} />
        </Card>
      </div>
    </PageMotion>
  );
}
