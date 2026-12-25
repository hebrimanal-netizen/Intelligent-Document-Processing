import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { reviewDocument } from "../api/documents";
import { Badge, Card, CategoryBadge, EmptyState, PageMotion, Pagination, Skeleton } from "../components/ui";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { formatDate } from "../lib/format";

export function ValidationPage() {
  const { documentsState, documentsError, capabilities, rememberDocument, pushToast, refreshDocuments } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("pending_review");
  const [sort, setSort] = useState("date");
  const [page, setPage] = useState(1);
  const [busyId, setBusyId] = useState<string | null>(null);
  const pageSize = 10;

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return documents
      .filter((item) => {
        const matchQuery = !needle || item.sourceName.toLowerCase().includes(needle);
        const matchStatus = status === "all" || item.workflowStatus === status;
        return matchQuery && matchStatus;
      })
      .sort((a, b) => (sort === "name" ? a.sourceName.localeCompare(b.sourceName, "fr") : String(b.createdAt || "").localeCompare(String(a.createdAt || ""))));
  }, [documents, query, status, sort]);

  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  async function decide(id: string, nextStatus: "validated" | "rejected" | "pending_review") {
    if (!capabilities) return;
    setBusyId(id);
    try {
      const next = await reviewDocument(capabilities, id, nextStatus);
      rememberDocument(next);
      await refreshDocuments();
      pushToast({ tone: "ok", title: "Décision enregistrée", detail: next.sourceName });
    } catch (err) {
      pushToast({ tone: "bad", title: "Décision refusée", detail: err instanceof Error ? err.message : "Erreur serveur" });
    } finally {
      setBusyId(null);
    }
  }

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Validation humaine</div>
        <h1>File de revue et décisions</h1>
        <p>Validez, rejetez ou renvoyez un document en revue. Un refus de classification reste soumis à une décision humaine.</p>
      </div>
      <Card>
        <div className="filters">
          <input value={query} onChange={(event) => { setQuery(event.target.value); setPage(1); }} placeholder="Rechercher…" />
          <select value={status} onChange={(event) => { setStatus(event.target.value); setPage(1); }}>
            <option value="pending_review">À vérifier</option>
            <option value="validated">Validés</option>
            <option value="rejected">Rejetés</option>
            <option value="failed">Échecs</option>
            <option value="all">Tous les statuts</option>
          </select>
          <select value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="date">Trier par date</option>
            <option value="name">Trier par nom</option>
          </select>
        </div>
        {documentsState === "loading" ? (
          <div className="grid"><Skeleton height={42} /><Skeleton height={42} /></div>
        ) : !slice.length ? (
          <EmptyState title="Aucun document dans cette file" detail={documentsError || "Aucun document ne correspond aux filtres."} />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Catégorie</th>
                  <th>Statut</th>
                  <th>Champs manquants</th>
                  <th>Date</th>
                  <th className="actions">Décision</th>
                </tr>
              </thead>
              <tbody>
                {slice.map((item) => (
                  <tr key={item.id} onClick={() => navigate(`/documents/${item.id}`)}>
                    <td>{item.sourceName}</td>
                    <td><CategoryBadge value={item.category} /></td>
                    <td><Badge value={item.workflowStatus || item.processingStatus} /></td>
                    <td>{item.missingFields.length}</td>
                    <td>{formatDate(item.createdAt)}</td>
                    <td className="actions" onClick={(event) => event.stopPropagation()}>
                      <div className="table-actions">
                        <Link className="ghost-btn" to={`/documents/${item.id}`}>Ouvrir</Link>
                        <button className="primary-btn" disabled={!capabilities?.review || busyId === item.id} onClick={() => void decide(item.id, "validated")}>Valider</button>
                        <button className="ghost-btn" disabled={!capabilities?.review || busyId === item.id} onClick={() => void decide(item.id, "rejected")}>Rejeter</button>
                      </div>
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
