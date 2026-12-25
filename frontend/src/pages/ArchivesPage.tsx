import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { fetchDocumentWorkflow, fetchWorkflowSummary, type WorkflowSummary } from "../api/workflows";
import { Badge, Card, CategoryBadge, EmptyState, PageMotion, Pagination, Skeleton, StatCard } from "../components/ui";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { categoryLabel, formatDate } from "../lib/format";

export function ArchivesPage() {
  const { capabilities, documentsState, documentsError } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const [summary, setSummary] = useState<WorkflowSummary | null>(null);
  const [archivedIds, setArchivedIds] = useState<Record<string, boolean>>({});
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("all");
  const [page, setPage] = useState(1);
  const pageSize = 10;

  useEffect(() => {
    if (!capabilities?.online) return;
    let cancelled = false;
    fetchWorkflowSummary()
      .then((payload) => {
        if (!cancelled) setSummary(payload);
      })
      .catch(() => {
        if (!cancelled) setSummary(null);
      });
    return () => {
      cancelled = true;
    };
  }, [capabilities?.online]);

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return documents
      .filter((item) => {
        const matchQuery = !needle || item.sourceName.toLowerCase().includes(needle) || categoryLabel(item.category).toLowerCase().includes(needle);
        const matchCategory = category === "all" || item.category === category;
        return matchQuery && matchCategory;
      })
      .sort((a, b) => String(b.processedAt || b.createdAt || "").localeCompare(String(a.processedAt || a.createdAt || "")));
  }, [documents, query, category]);

  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  useEffect(() => {
    if (!capabilities?.online || !slice.length) return;
    let cancelled = false;
    Promise.all(
      slice.map(async (item) => {
        try {
          const workflow = await fetchDocumentWorkflow(item.id);
          const archived = Boolean(workflow.history?.some((event) => event.event === "archived"));
          return [item.id, archived] as const;
        } catch {
          return [item.id, false] as const;
        }
      }),
    ).then((entries) => {
      if (cancelled) return;
      setArchivedIds((current) => {
        const next = { ...current };
        for (const [id, archived] of entries) next[id] = archived;
        return next;
      });
    });
    return () => {
      cancelled = true;
    };
  }, [capabilities?.online, slice.map((item) => item.id).join("|")]);

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Archives</div>
        <h1>État d'archivage des documents</h1>
        <p>Suivi des documents archivés. L'état de chaque ligne vient de l'historique du document.</p>
      </div>

      <div className="grid stats-grid" style={{ marginBottom: 16 }}>
        <StatCard label="Documents archivés" value={summary?.archived == null ? "—" : String(summary.archived)} hint="Valeur fournie par le serveur" />
        <StatCard label="Archive disponible" value={summary?.archive_root ? "Oui" : "—"} hint={summary?.archive_root ? "Les documents archivés peuvent être consultés" : "Information non fournie"} />
      </div>

      <Card>
        <div className="filters">
          <input value={query} onChange={(event) => { setQuery(event.target.value); setPage(1); }} placeholder="Rechercher…" />
          <select value={category} onChange={(event) => { setCategory(event.target.value); setPage(1); }}>
            <option value="all">Toutes les catégories</option>
            <option value="invoice">Factures</option>
            <option value="contract">Contrats</option>
            <option value="form">Formulaires</option>
            <option value="administrative">Administratifs</option>
            <option value="unknown">Refus de classification</option>
          </select>
        </div>
        {documentsState === "loading" ? (
          <div className="grid"><Skeleton height={42} /><Skeleton height={42} /></div>
        ) : !slice.length ? (
          <EmptyState title="Aucun document" detail={documentsError || "La liste d'archives s'appuie sur les documents réellement présents."} />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Catégorie</th>
                  <th>Archive</th>
                  <th>Statut</th>
                  <th>Traité le</th>
                  <th className="actions">Fiche</th>
                </tr>
              </thead>
              <tbody>
                {slice.map((item) => (
                  <tr key={item.id} onClick={() => navigate(`/documents/${item.id}`)}>
                    <td>{item.sourceName}</td>
                    <td><CategoryBadge value={item.category} /></td>
                    <td>{archivedIds[item.id] == null ? "Lecture…" : archivedIds[item.id] ? <span className="badge ok">Archivé</span> : <span className="badge neutral">Non confirmé</span>}</td>
                    <td><Badge value={item.workflowStatus || item.processingStatus} /></td>
                    <td>{formatDate(item.processedAt)}</td>
                    <td className="actions" onClick={(event) => event.stopPropagation()}>
                      <Link className="ghost-btn" to={`/documents/${item.id}`}>Ouvrir</Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={safePage} pages={pages} total={filtered.length} onPage={setPage} />
      </Card>
    </PageMotion>
  );
}
