import { Banner, Card, EmptyState, PageMotion, Skeleton, StatCard } from "../components/ui";
import { BarChart, DonutChart, LineChart } from "../components/charts";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { readStatNumber } from "../api/normalize";
import { categoryLabel, meanOcrConfidence, statusLabel } from "../lib/format";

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

export function AnalyticsPage() {
  const { capabilities, statsPayload, statsError, statsState } = useAppState();
  const documents = useVisibleDocuments();
  const stats = asStats(statsPayload);

  const total = readStatNumber(statsPayload, ["total", "total_documents"]);
  const processed = readStatNumber(statsPayload, ["processed", "processed_count"]);
  const failed = readStatNumber(statsPayload, ["failed"]);
  const flagged = readStatNumber(statsPayload, ["flagged"]);
  const unknownRefusals = readStatNumber(statsPayload, ["unknown_refusals"]);
  const pendingReview =
    stats?.workflow && typeof stats.workflow === "object" && typeof (stats.workflow as Record<string, unknown>).pending_review === "number"
      ? Number((stats.workflow as Record<string, number>).pending_review)
      : null;

  const successRate = total && processed != null && total > 0 ? Math.round((processed / total) * 100) : null;

  const categorySource = stats?.by_category && typeof stats.by_category === "object" ? (stats.by_category as Record<string, number>) : null;
  const categories = ["invoice", "contract", "form", "administrative", "unknown"].map((key) => ({
    label: categoryLabel(key),
    value: categorySource ? Number(categorySource[key] ?? 0) : documents.filter((item) => item.category === key).length,
    color: COLORS[key],
  }));

  const evolution = Array.isArray(stats?.evolution)
    ? (stats.evolution as Array<Record<string, unknown>>)
        .map((item) => ({ label: String(item.date ?? ""), value: Number(item.processed ?? item.uploaded ?? 0) }))
        .filter((item) => item.label)
    : [];

  const durations = documents
    .map((item) => {
      if (!item.createdAt || !item.processedAt) return null;
      const start = new Date(item.createdAt).getTime();
      const end = new Date(item.processedAt).getTime();
      if (Number.isNaN(start) || Number.isNaN(end) || end < start) return null;
      return Math.round((end - start) / 1000);
    })
    .filter((value): value is number => value != null);

  const ocrScores = documents
    .map((item) => meanOcrConfidence(item.result.ocr?.pages))
    .filter((value): value is number => value != null);

  const workflowItems =
    stats?.workflow && typeof stats.workflow === "object"
      ? Object.entries(stats.workflow as Record<string, number>).map(([label, value]) => ({ label: statusLabel(label), value: Number(value) }))
      : [];

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Analyses et statistiques</div>
        <h1>Lecture réelle du pipeline</h1>
        <p>Les graphiques n'utilisent que les statistiques et documents réellement reçus du serveur.</p>
      </div>

      {!capabilities?.stats ? (
        <Banner tone="warn">{statsError || "Les statistiques ne sont pas disponibles pour le moment."}</Banner>
      ) : null}

      {statsState === "loading" ? (
        <div className="grid stats-grid">{Array.from({ length: 5 }).map((_, index) => <Card key={index}><Skeleton height={18} /><div style={{ height: 12 }} /><Skeleton height={32} /></Card>)}</div>
      ) : null}

      {!documents.length && !statsPayload ? (
        <Card>
          <EmptyState title="Pas encore de matière analytique" detail="Aucun document traité et aucune statistique serveur ne sont disponibles." />
        </Card>
      ) : (
        <>
          <div className="grid stats-grid">
            <StatCard label="Total" value={total == null ? "—" : String(total)} hint="Serveur" />
            <StatCard label="Traités" value={processed == null ? "—" : String(processed)} hint="Serveur" />
            <StatCard label="Taux traités" value={successRate == null ? "—" : `${successRate} %`} hint="processed / total, uniquement si les deux valeurs existent" />
            <StatCard label="À vérifier" value={pendingReview == null ? (flagged == null ? "—" : String(flagged)) : String(pendingReview)} hint="pending_review ou flagged" />
            <StatCard label="Refus de classification" value={unknownRefusals == null ? "—" : String(unknownRefusals)} hint="Documents sans catégorie confirmée" />
          </div>

          <div className="grid two-col" style={{ marginTop: 16 }}>
            <Card>
              <h3>Répartition des catégories</h3>
              {categories.some((item) => item.value > 0) ? <DonutChart slices={categories.filter((item) => item.value > 0)} /> : <EmptyState title="Aucune catégorie" detail="Aucune classification réelle n'est disponible." />}
            </Card>
            <Card>
              <h3>Documents traités dans le temps</h3>
              {evolution.length ? <LineChart points={evolution} /> : <EmptyState title="Pas de série" detail="Le serveur n'a pas fourni d'évolution." />}
            </Card>
            <Card>
              <h3>Workflow</h3>
              {workflowItems.length ? <BarChart items={workflowItems} /> : <EmptyState title="Workflow indisponible" detail="Le serveur n'a pas fourni la répartition des statuts." />}
            </Card>
            <Card>
              <h3>Erreurs et délais</h3>
              <p>Échecs : <strong>{failed == null ? "non fourni" : failed}</strong></p>
              {durations.length ? (
                <p>Délai observé moyen entre l'import et la fin du traitement : <strong>{Math.round(durations.reduce((sum, item) => sum + item, 0) / durations.length)} s</strong></p>
              ) : (
                <p className="muted">Aucun couple created_at / processed_at n'est disponible pour calculer un délai.</p>
              )}
              {ocrScores.length ? (
                <p>Confiance OCR moyenne observée : <strong>{Math.round((ocrScores.reduce((sum, item) => sum + item, 0) / ocrScores.length) * 100)} %</strong></p>
              ) : (
                <p className="muted">Aucune confiance OCR n'a été fournie.</p>
              )}
            </Card>
          </div>
        </>
      )}
    </PageMotion>
  );
}
