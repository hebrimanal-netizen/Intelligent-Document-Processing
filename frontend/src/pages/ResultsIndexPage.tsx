import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Badge, Card, CategoryBadge, EmptyState, PageMotion, Pagination, Skeleton } from "../components/ui";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { categoryLabel, formatDate } from "../lib/format";

export function ResultsIndexPage() {
  const { documentsState, documentsError } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return documents.filter((item) => !needle || item.sourceName.toLowerCase().includes(needle) || categoryLabel(item.category).toLowerCase().includes(needle));
  }, [documents, query]);
  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Résultats IA</div>
        <h1>Sorties du pipeline</h1>
        <p>Chaque ligne ouvre le résultat réellement renvoyé par le serveur pour ce document.</p>
      </div>
      <Card>
        <div className="filters">
          <input value={query} onChange={(event) => { setQuery(event.target.value); setPage(1); }} placeholder="Rechercher un résultat…" />
        </div>
        {documentsState === "loading" ? (
          <div className="grid"><Skeleton height={42} /><Skeleton height={42} /></div>
        ) : !slice.length ? (
          <EmptyState title="Aucun résultat" detail={documentsError || "Aucun document traité n'est disponible."} />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Document</th><th>Catégorie</th><th>Statut</th><th>Champs à vérifier</th><th>Date</th><th className="actions">Résultat</th></tr>
              </thead>
              <tbody>
                {slice.map((item) => (
                  <tr key={item.id} onClick={() => navigate(`/results/${item.id}`)}>
                    <td>{item.sourceName}</td>
                    <td><CategoryBadge value={item.category} /></td>
                    <td><Badge value={item.processingStatus} /></td>
                    <td>{item.missingFields.length || "—"}</td>
                    <td>{formatDate(item.processedAt || item.createdAt)}</td>
                    <td className="actions" onClick={(event) => event.stopPropagation()}>
                      <Link className="ghost-btn" to={`/results/${item.id}`}>Ouvrir</Link>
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
