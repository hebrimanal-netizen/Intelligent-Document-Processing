import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { downloadUrl, fileUrl } from "../api/documents";
import { Badge, Card, CategoryBadge, EmptyState, PageMotion, Pagination, Skeleton } from "../components/ui";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { categoryLabel, formatBytes, formatDate } from "../lib/format";

export function DocumentsPage() {
  const { documentsState, documentsError, capabilities } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("all");
  const [status, setStatus] = useState("all");
  const [sort, setSort] = useState("date");
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    const list = documents.filter((item) => {
      const matchQuery = !needle || item.sourceName.toLowerCase().includes(needle) || categoryLabel(item.category).toLowerCase().includes(needle);
      const matchCategory = category === "all" || item.category === category;
      const matchStatus = status === "all" || item.processingStatus === status || item.workflowStatus === status;
      return matchQuery && matchCategory && matchStatus;
    });
    return list.sort((a, b) => {
      if (sort === "type") return a.category.localeCompare(b.category);
      if (sort === "name") return a.sourceName.localeCompare(b.sourceName, "fr");
      if (sort === "status") return String(a.workflowStatus || a.processingStatus).localeCompare(String(b.workflowStatus || b.processingStatus));
      return String(b.createdAt || "").localeCompare(String(a.createdAt || ""));
    });
  }, [documents, query, category, status, sort]);

  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Bibliothèque</div>
        <h1>Documents</h1>
        <p>Recherche, filtres, tri et pagination uniquement sur les documents réellement disponibles.</p>
      </div>
      <Card>
        <div className="filters">
          <input value={query} onChange={(event) => { setQuery(event.target.value); setPage(1); }} placeholder="Rechercher un document…" />
          <select value={category} onChange={(event) => { setCategory(event.target.value); setPage(1); }}>
            <option value="all">Toutes les catégories</option>
            <option value="invoice">Factures</option>
            <option value="contract">Contrats</option>
            <option value="form">Formulaires</option>
            <option value="administrative">Administratifs</option>
            <option value="unknown">Refus de classification</option>
          </select>
          <select value={status} onChange={(event) => { setStatus(event.target.value); setPage(1); }}>
            <option value="all">Tous les statuts</option>
            <option value="processed">Traité</option>
            <option value="partial">Partiel</option>
            <option value="failed">Échec</option>
            <option value="pending_review">À vérifier</option>
            <option value="validated">Validé</option>
            <option value="rejected">Rejeté</option>
          </select>
          <select value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="date">Trier par date</option>
            <option value="name">Trier par nom</option>
            <option value="type">Trier par catégorie</option>
            <option value="status">Trier par statut</option>
          </select>
        </div>

        {documentsState === "loading" ? (
          <div className="grid"><Skeleton height={42} /><Skeleton height={42} /><Skeleton height={42} /></div>
        ) : !slice.length ? (
          <EmptyState title="Aucun document à afficher" detail={documentsError || "La liste est vide. Aucun enregistrement n'a été inventé."} />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Catégorie</th>
                  <th>Traitement</th>
                  <th>Workflow</th>
                  <th>Taille</th>
                  <th>Date</th>
                  <th className="actions">Actions</th>
                </tr>
              </thead>
              <tbody>
                {slice.map((item) => {
                  const download = capabilities ? downloadUrl(capabilities, item.id) : null;
                  const original = capabilities ? fileUrl(capabilities, item.id) : null;
                  return (
                    <tr key={item.id} onClick={() => navigate(`/documents/${item.id}`)}>
                      <td><strong>{item.sourceName}</strong></td>
                      <td><CategoryBadge value={item.category} /></td>
                      <td><Badge value={item.processingStatus} /></td>
                      <td><Badge value={item.workflowStatus} /></td>
                      <td>{formatBytes(item.sizeBytes)}</td>
                      <td>{formatDate(item.createdAt)}</td>
                      <td className="actions" onClick={(event) => event.stopPropagation()}>
                        <div className="table-actions">
                          <Link className="ghost-btn" to={`/documents/${item.id}`}>Fiche</Link>
                          <Link className="ghost-btn" to={`/results/${item.id}`}>Résultat</Link>
                          {download ? <a className="ghost-btn" href={download}>JSON</a> : null}
                          {original ? <a className="ghost-btn" href={original}>Fichier</a> : null}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        <Pagination page={safePage} pages={pages} total={filtered.length} onPage={setPage} />
      </Card>
    </PageMotion>
  );
}
