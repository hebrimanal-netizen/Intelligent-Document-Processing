import { Link } from "react-router-dom";
import { Banner, Card, EmptyState, PageMotion, Skeleton, StatCard, Badge, CategoryBadge } from "../components/ui";
import { BarChart, DonutChart, LineChart } from "../components/charts";
import { useEffect, useState } from "react";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { useAuth } from "../context/AuthContext";
import { categoryLabel, formatDate } from "../lib/format";
import { readStatNumber } from "../api/normalize";
import { fetchNotifications, fetchWorkflowSummary, type NotificationItem, type WorkflowSummary } from "../api/workflows";
import { repairText } from "../lib/text";
import { publicMessage, publicNotice } from "../lib/publicMessage";

const COLORS: Record<string, string> = {
  invoice: "var(--cat-invoice)",
  contract: "var(--cat-contract)",
  form: "var(--cat-form)",
  administrative: "var(--cat-administrative)",
  unknown: "var(--cat-unknown)",
};

function asStats(payload: unknown): Record<string, unknown> | null {
  return payload && typeof payload === "object" ? (payload as Record<string, unknown>) : null;
}

function serviceState(online: boolean, healthStatus?: string): { label: string; tone: "ok" | "warn" | "bad" } {
  if (!online) return { label: "Service indisponible", tone: "bad" };
  if (healthStatus === "ok") return { label: "Service opérationnel", tone: "ok" };
  if (healthStatus === "degraded") return { label: "Service partiellement disponible", tone: "warn" };
  return { label: "Service joignable", tone: "warn" };
}

export function DashboardPage() {
  const { capabilities, backendState, documentsState, statsPayload, statsState, health, refreshBackend } = useAppState();
  const { user } = useAuth();
  const documents = useVisibleDocuments();
  const stats = asStats(statsPayload);

  const total = readStatNumber(statsPayload, ["total", "total_documents"]);
  const processed = readStatNumber(statsPayload, ["processed", "processed_count"]);
  const queuedFromApi = readStatNumber(statsPayload, ["queued"]);
  const queuedFromWorkflow =
    stats?.workflow && typeof stats.workflow === "object"
      ? Number((stats.workflow as Record<string, number>).uploaded ?? 0) + Number((stats.workflow as Record<string, number>).processing ?? 0)
      : null;
  const queued = queuedFromApi ?? queuedFromWorkflow;
  const pendingReview =
    stats?.workflow && typeof stats.workflow === "object" && typeof (stats.workflow as Record<string, unknown>).pending_review === "number"
      ? Number((stats.workflow as Record<string, number>).pending_review)
      : null;
  const validated = readStatNumber(statsPayload, ["validated", "validated_count"]);
  const failed = readStatNumber(statsPayload, ["failed"]);
  const rejected = readStatNumber(statsPayload, ["rejected", "rejected_count"]);
  const online = Boolean(capabilities?.online);
  const service = serviceState(online, health?.status);
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [workflowSummary, setWorkflowSummary] = useState<WorkflowSummary | null>(null);
  const [workflowError, setWorkflowError] = useState<string | null>(null);

  useEffect(() => {
    if (!online || !user) return;
    let cancelled = false;
    setWorkflowError(null);
    Promise.all([fetchNotifications(), fetchWorkflowSummary()])
      .then(([notes, summary]) => {
        if (cancelled) return;
        setNotifications(notes.items ?? []);
        setWorkflowSummary(summary);
      })
      .catch((error: unknown) => {
        if (!cancelled) {
          setNotifications([]);
          setWorkflowSummary(null);
          setWorkflowError(error instanceof Error ? publicMessage(error.message, "Les notifications n'ont pas pu être lues.") : "Les notifications n'ont pas pu être lues.");
        }
      });
    return () => {
      cancelled = true;
    };
  }, [online, total, user]);

  const categorySource =
    stats?.by_category && typeof stats.by_category === "object"
      ? (stats.by_category as Record<string, number>)
      : null;

  const categoryCounts = ["invoice", "contract", "form", "administrative", "unknown"].map((key) => ({
    key,
    label: categoryLabel(key),
    value: categorySource ? Number(categorySource[key] ?? 0) : documents.filter((item) => item.category === key).length,
    color: COLORS[key],
  }));
  const unclassified = documents.filter((item) => !item.category || item.category === "none").length;
  if (unclassified > 0) {
    categoryCounts.push({
      key: "none",
      label: "Non classé",
      value: unclassified,
      color: "var(--muted)",
    });
  }

  const evolution = Array.isArray(stats?.evolution)
    ? (stats?.evolution as Array<Record<string, unknown>>)
        .map((item) => ({
          label: String(item.date ?? ""),
          value: Number(item.processed ?? item.uploaded ?? 0),
        }))
        .filter((item) => item.label)
    : [];

  const loading = backendState === "loading" || documentsState === "loading" || statsState === "loading";
  const recent = documents.slice(0, 8);

  return (
    <PageMotion>
      <section className="hero">
        <div>
          <div className="kicker">Pilotage documentaire</div>
          <h1 className="hero-title">Tableau de bord</h1>
          <p className="hero-copy">
            Suivi des documents, des traitements et des validations. Les chiffres affichés proviennent uniquement du serveur.
          </p>
          <div className="row" style={{ marginTop: 18 }}>
            <Link to="/import" className="primary-btn">Importer un document</Link>
            <Link to="/validation" className="ghost-btn">Ouvrir la file de validation</Link>
          </div>
        </div>
        <div className="service-state">
          <div className="status-pill">
            <span className={`status-dot ${service.tone === "ok" ? "ok" : service.tone === "bad" ? "bad" : ""}`} />
            {service.label}
          </div>
          <p className="muted">État global du service</p>
        </div>
      </section>

      {!online ? (
        <Banner tone="error" action={<button className="ghost-btn" onClick={() => void refreshBackend()}>Réessayer</button>}>
          Le service est injoignable. Aucune statistique n'est simulée.
        </Banner>
      ) : null}

      {loading ? (
        <div className="grid stats-grid">
          {Array.from({ length: 4 }).map((_, index) => (
            <Card key={index}><Skeleton height={18} /><div style={{ height: 12 }} /><Skeleton height={32} /></Card>
          ))}
        </div>
      ) : (
        <div className="grid stats-grid">
          <StatCard label="Nombre total de documents" value={total == null ? "—" : String(total)} hint={total == null ? "Non fourni par le serveur" : "Documents actifs"} />
          <StatCard label="Documents traités" value={processed == null ? "—" : String(processed)} hint={processed == null ? "Non fourni par le serveur" : "Traitement terminé"} />
          <StatCard label="Documents en attente" value={queued == null ? "—" : String(queued)} hint={queued == null ? "Non fourni par le serveur" : "Importés ou en cours"} />
          <StatCard label="Documents à valider" value={pendingReview == null || Number.isNaN(pendingReview) ? "—" : String(pendingReview)} hint={pendingReview == null ? "Non fourni par le serveur" : "En attente de validation humaine"} />
        </div>
      )}

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <Card>
          <h3>Répartition par catégorie</h3>
          {categoryCounts.some((item) => item.value > 0) ? (
            <DonutChart slices={categoryCounts.filter((item) => item.value > 0)} />
          ) : (
            <EmptyState title="Aucune catégorie" detail="Le serveur n'a encore renvoyé aucun document classé." />
          )}
        </Card>
        <Card>
          <h3>Résultats de traitement</h3>
          {(() => {
            const items = [
              { label: "Traités", value: processed },
              { label: "À valider", value: pendingReview },
              { label: "Validés", value: validated },
              { label: "Rejetés", value: rejected },
              { label: "Échecs", value: failed },
            ].filter((item): item is { label: string; value: number } => item.value != null);
            return items.length ? <BarChart items={items} /> : <p className="muted">Aucun résultat de traitement n'est disponible.</p>;
          })()}
        </Card>
      </div>

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <Card>
          <div className="row">
            <h3>Activité récente</h3>
            <span className="spacer" />
            <Link to="/documents" className="ghost-btn">Voir tout</Link>
          </div>
          {!recent.length ? (
            <EmptyState title="Aucun document" detail="La liste reste vide tant que le serveur n'a renvoyé aucun document." />
          ) : (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Document</th><th>Catégorie</th><th>Statut</th><th>Date</th></tr>
                </thead>
                <tbody>
                  {recent.map((item) => (
                    <tr key={item.id}>
                      <td><Link to={`/documents/${item.id}`}>{item.sourceName}</Link></td>
                      <td><CategoryBadge value={item.category} /></td>
                      <td><Badge value={item.workflowStatus || item.processingStatus} /></td>
                      <td>{formatDate(item.createdAt)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
        <Card>
          <h3>Historique des traitements</h3>
          {evolution.length ? <LineChart points={evolution} /> : <EmptyState title="Pas d'historique" detail="Le serveur n'a pas fourni de série temporelle." />}
        </Card>
      </div>

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <Card>
          <div className="row">
            <h3>Notifications</h3>
            <span className="spacer" />
            <Link to="/automatisation" className="ghost-btn">Voir les notifications</Link>
          </div>
          {!notifications.length ? (
            <EmptyState title="Aucune notification non lue" detail="Les signalements apparaissent ici après un traitement réel." />
          ) : (
            notifications.slice(0, 6).map((item) => (
              <div className="notice-item" key={item.id}>
                <strong>{repairText(item.title) || "Notification"}</strong>
                <div className="muted">{publicNotice(repairText(item.detail)) || "Sans détail"}</div>
              </div>
            ))
          )}
        </Card>
        <Card>
          <h3>Suivi des validations</h3>
          {workflowSummary ? (
            <div className="meta-list">
              <p>À valider : {workflowSummary.pending_review ?? "—"}</p>
              <p>Validés : {workflowSummary.validated ?? "—"}</p>
              <p>Signalés : {workflowSummary.signaled ?? "—"}</p>
              <p>Archivés : {workflowSummary.archived ?? "—"}</p>
            </div>
          ) : (
            <p className="muted">{workflowError || "Le suivi des validations n'a pas encore été renvoyé par le serveur."}</p>
          )}
        </Card>
      </div>
    </PageMotion>
  );
}
