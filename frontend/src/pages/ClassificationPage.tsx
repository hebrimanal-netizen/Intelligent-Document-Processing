import { useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { readStatNumber } from "../api/normalize";
import { Badge, Card, CategoryBadge, EmptyState, PageMotion, Pagination, Skeleton, StatCard } from "../components/ui";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import { categoryLabel, formatDate, meanOcrConfidence } from "../lib/format";

export function ClassificationPage() {
  const { documentsState, documentsError, statsPayload } = useAppState();
  const documents = useVisibleDocuments();
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("all");
  const [sort, setSort] = useState("date");
  const [page, setPage] = useState(1);
  const pageSize = 10;
  const unknownRefusals = readStatNumber(statsPayload, ["unknown_refusals"]);

  const filtered = useMemo(() => {
    const needle = query.trim().toLowerCase();
    return documents
      .filter((item) => {
        const matchQuery = !needle || item.sourceName.toLowerCase().includes(needle) || categoryLabel(item.category).toLowerCase().includes(needle);
        const matchCategory = category === "all" || item.category === category || (category === "unknown" && item.classificationRefused);
        return matchQuery && matchCategory;
      })
      .sort((a, b) => {
        if (sort === "category") return a.category.localeCompare(b.category);
        if (sort === "name") return a.sourceName.localeCompare(b.sourceName, "fr");
        return String(b.processedAt || b.createdAt || "").localeCompare(String(a.processedAt || a.createdAt || ""));
      });
  }, [documents, query, category, sort]);

  const pages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const safePage = Math.min(page, pages);
  const slice = filtered.slice((safePage - 1) * pageSize, safePage * pageSize);
  const refusedCount = documents.filter((item) => item.classificationRefused || item.category === "unknown").length;

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Classification IA</div>
        <h1>Catégories prédites par le pipeline</h1>
        <p>Les quatre catégories métier sont facture, contrat, formulaire et document administratif. unknown est un refus, pas une cinquième catégorie.</p>
      </div>

      <div className="grid stats-grid" style={{ marginBottom: 16 }}>
        <StatCard label="Documents listés" value={String(documents.length)} hint="Documents actifs" />
        <StatCard label="Refus de classification" value={unknownRefusals == null ? (documents.length ? String(refusedCount) : "—") : String(unknownRefusals)} hint="Documents sans catégorie confirmée" />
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
          <select value={sort} onChange={(event) => setSort(event.target.value)}>
            <option value="date">Trier par date</option>
            <option value="name">Trier par nom</option>
            <option value="category">Trier par catégorie</option>
          </select>
        </div>

        {documentsState === "loading" ? (
          <div className="grid"><Skeleton height={42} /><Skeleton height={42} /></div>
        ) : !slice.length ? (
          <EmptyState title="Aucune classification à afficher" detail={documentsError || "Aucun document classé n'a été renvoyé."} />
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Document</th>
                  <th>Catégorie</th>
                  <th>Confiance OCR</th>
                  <th>Statut</th>
                  <th>Date</th>
                  <th className="actions">Résultat</th>
                </tr>
              </thead>
              <tbody>
                {slice.map((item) => {
                  const confidence = meanOcrConfidence(item.result.ocr?.pages);
                  return (
                    <tr key={item.id} onClick={() => navigate(`/documents/${item.id}`)}>
                      <td>{item.sourceName}</td>
                      <td><CategoryBadge value={item.category} /></td>
                      <td>{confidence == null ? "Non fournie" : `${Math.round(confidence * 100)} %`}</td>
                      <td><Badge value={item.workflowStatus || item.processingStatus} /></td>
                      <td>{formatDate(item.processedAt || item.createdAt)}</td>
                      <td className="actions" onClick={(event) => event.stopPropagation()}>
                        <Link className="ghost-btn" to={`/results/${item.id}`}>Ouvrir</Link>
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
