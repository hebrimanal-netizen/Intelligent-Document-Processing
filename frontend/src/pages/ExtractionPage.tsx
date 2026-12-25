import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Badge, Card, CategoryBadge, EmptyState, PageMotion, Pagination, Skeleton } from "../components/ui";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { FIELD_LABELS } from "../lib/fields";
import { categoryLabel, formatDate } from "../lib/format";

export function ExtractionPage() {
  const { documentsState, documentsError } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [missingOnly, setMissingOnly] = useState("all");
  const [sort, setSort] = useState("missing");
  const [page, setPage] = useState(1);
  const pageSize = 10;

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return documents
      .filter((item) => {
        const matchQuery = !needle || item.sourceName.toLowerCase().includes(needle);
        const matchMissing = missingOnly === "all" || (missingOnly === "missing" ? item.missingFields.length > 0 : item.missingFields.length === 0);
        return matchQuery && matchMissing;
      })
      .sort((a, b) => {
        if (sort === "name") return a.sourceName.localeCompare(b.sourceName, "fr");
        if (sort === "category") return a.category.localeCompare(b.category);
        return b.missingFields.length - a.missingFields.length;
      });
  }, [documents, query, missingOnly, sort]);

  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Extraction intelligente</div>
        <h1>Champs extraits et valeurs manquantes</h1>
        <p>Les champs absents restent nuls. Cette page n'invente aucune valeur et s'appuie uniquement sur la liste des documents.</p>
      </div>
      <Card>
        <div className="filters">
          <input value={query} onChange={(event) => { setQuery(event.target.value); setPage(1); }} placeholder="Rechercher…" />
          <select value={missingOnly} onChange={(event) => { setMissingOnly(event.target.value); setPage(1); }}>
            <option value="all">Tous les documents</option>
            <option value="missing">Avec champs manquants</option>
            <option value="complete">Sans champ manquant signalé</option>
          </select>
          <select value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="missing">Trier par champs manquants</option>
            <option value="name">Trier par nom</option>
            <option value="category">Trier par catégorie</option>
          </select>
        </div>
        {documentsState === "loading" ? (
          <div className="grid"><Skeleton height={42} /><Skeleton height={42} /></div>
        ) : !slice.length ? (
          <EmptyState title="Aucune extraction à afficher" detail={documentsError || "Aucun document n'est disponible."} />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Catégorie</th>
                  <th>Champs manquants</th>
                  <th>Corrections</th>
                  <th>Statut</th>
                  <th>Date</th>
                  <th className="actions">Fiche</th>
                </tr>
              </thead>
              <tbody>
                {slice.map((item) => (
                  <tr key={item.id} onClick={() => navigate(`/documents/${item.id}`)}>
                    <td>{item.sourceName}</td>
                    <td><CategoryBadge value={item.category} /></td>
                    <td>
                      {item.classificationRefused || item.category === "unknown"
                        ? "Refus : aucun champ inventé"
                        : item.missingFields.length
                          ? item.missingFields.map((key) => FIELD_LABELS[key] || key).join(", ")
                          : "Aucun signalé"}
                    </td>
                    <td>{item.corrections.length}</td>
                    <td><Badge value={item.workflowStatus || item.processingStatus} /></td>
                    <td>{formatDate(item.processedAt || item.createdAt)}</td>
                    <td className="actions" onClick={(event) => event.stopPropagation()}>
                      <Link className="ghost-btn" to={`/documents/${item.id}`}>Corriger</Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        <Pagination page={safePage} pages={pages} total={filtered.length} onPage={setPage} />
        <p className="muted" style={{ marginTop: 10 }}>Catégories affichées : {["invoice", "contract", "form", "administrative"].map(categoryLabel).join(", ")}.</p>
      </Card>
    </PageMotion>
  );
}
