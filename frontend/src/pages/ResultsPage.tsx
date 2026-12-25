import { useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { originalUrl } from "../api/documents";
import { keywordsOf } from "../api/normalize";
import { ExtractionPanel } from "../components/ExtractionPanel";
import { OcrPreview } from "../components/OcrPreview";
import { Badge, Banner, Card, CategoryBadge, EmptyState, PageMotion, Skeleton } from "../components/ui";
import { useAppState } from "../context/AppState";
import { useRemoteDocument } from "../hooks/useRemoteDocument";
import { categoryLabel, meanOcrConfidence, statusLabel } from "../lib/format";
import { publicMessages, publicResultView } from "../lib/publicMessage";

export function ResultsPage() {
  const { id } = useParams();
  const { capabilities, rememberDocument } = useAppState();
  const { document, state, error } = useRemoteDocument(id, true);
  const [copied, setCopied] = useState(false);
  const result = document?.result;
  const keywords = keywordsOf(result ?? null);
  const category = result?.classification?.displayed_category || result?.classification?.final_document_type || result?.document_type || document?.category || "unknown";
  const refused = category === "unknown" || Boolean(document?.classificationRefused);
  const missing = document?.missingFields ?? [];
  const ocrConfidence = meanOcrConfidence(result?.ocr?.pages);
  const original = document && capabilities ? originalUrl(capabilities, document.id) : null;
  const json = useMemo(() => JSON.stringify(publicResultView(document?.raw ?? result ?? {}), null, 2), [document, result]);
  const isPdf = (document?.mimeType || "").includes("pdf") || Boolean(document?.sourceName.toLowerCase().endsWith(".pdf"));
  const publicErrors = publicMessages(result?.errors);

  if (state === "loading" && !document) {
    return (
      <PageMotion>
        <Card><Skeleton height={28} /><div style={{ height: 12 }} /><Skeleton height={180} /></Card>
      </PageMotion>
    );
  }

  if (!document) {
    return (
      <PageMotion>
        <EmptyState title="Résultat introuvable" detail={error || "Aucun résultat réel n'est chargé pour cet identifiant."} />
        <Link to="/import" className="primary-btn">Aller à l'importation</Link>
      </PageMotion>
    );
  }

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Résultats IA</div>
        <h1>{document.sourceName}</h1>
        <p>Les prédictions sont affichées comme des sorties de modèle, jamais comme une vérité certaine.</p>
      </div>

      <div className="row" style={{ marginBottom: 16 }}>
        <Badge value={result?.processing_status || document.processingStatus} />
        <Badge value={document.workflowStatus} />
        <CategoryBadge value={category} />
        {original ? <a className="ghost-btn" href={original} target="_blank" rel="noreferrer">Document original</a> : null}
        <Link className="ghost-btn" to={`/documents/${document.id}`}>Fiche document</Link>
      </div>

      {refused ? (
        <Banner tone="error">Refus de classification : unknown n'est pas une catégorie métier. Aucun champ n'est inventé.</Banner>
      ) : null}
      {result?.processing_status === "partial" || document.processingStatus === "partial" ? (
        <Banner tone="warn">Résultat partiel. Une vérification humaine est recommandée.</Banner>
      ) : null}
      {result?.ocr_quality?.too_noisy ? (
        <Banner tone="warn">
          OCR trop bruité pour être présenté comme fiable
          {typeof result.ocr_quality.score === "number" ? ` (score ${result.ocr_quality.score})` : ""}.
          Les champs absents restent vides.
        </Banner>
      ) : null}

      <div className="grid three-col">
        <Card>
          <h3>Classification</h3>
          <div className="stat-card"><div className="value">{categoryLabel(category)}</div></div>
          <p className="muted">Catégorie proposée : {categoryLabel(category)}.</p>
        </Card>
        <Card>
          <h3>Qualité OCR</h3>
          {ocrConfidence == null ? (
            <p className="muted">Aucun score de lecture n'est disponible pour ce document.</p>
          ) : (
            <>
              <div className="stat-card"><div className="value">{Math.round(ocrConfidence * 100)} %</div></div>
              <p className="muted">Qualité de lecture observée sur le document.</p>
            </>
          )}
        </Card>
        <Card>
          <h3>État</h3>
          <Badge value={document.processingStatus} />
          <p className="muted">Workflow : {document.workflowStatus ? statusLabel(document.workflowStatus) : "non fourni"}</p>
          {missing.length ? <p style={{ color: "var(--warn)" }}>{missing.length} champ(s) à vérifier</p> : <p className="muted">Aucun champ manquant signalé.</p>}
          {document.duplicates?.is_duplicate ? <p style={{ color: "var(--warn)" }}>Doublon détecté. Revue humaine requise.</p> : null}
        </Card>
      </div>

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <Card>
          <h3>Informations extraites et correction</h3>
          <ExtractionPanel document={document} capabilities={capabilities} onSaved={rememberDocument} />
        </Card>
        <Card>
          <h3>Mots-clés</h3>
          {!keywords?.keywords?.length ? (
            <EmptyState title="Aucun mot-clé" detail="Aucun mot-clé n'a été renvoyé pour ce document." />
          ) : (
            <div className="chips">
              {keywords.keywords.map((item) => (
                <span className="chip" key={`${item.keyword}-${item.score}`}>{item.keyword} · {item.score.toFixed(4)}</span>
              ))}
            </div>
          )}
        </Card>
      </div>

      {original ? (
        <div style={{ marginTop: 16 }}>
          <Card>
            <h3>Aperçu et zones OCR</h3>
            <OcrPreview src={original} alt={document.sourceName} pages={result?.ocr?.pages} isPdf={isPdf} />
          </Card>
        </div>
      ) : null}

      <div className="grid two-col" style={{ marginTop: 16 }}>
        <Card>
          <h3>Texte OCR</h3>
          <div className="ocr-text">{result?.extracted_text || result?.ocr?.full_text || "Aucun texte OCR renvoyé."}</div>
        </Card>
        <Card>
          <div className="row">
            <h3>JSON structuré</h3>
            <span className="spacer" />
            <button
              className="ghost-btn"
              onClick={async () => {
                await navigator.clipboard.writeText(json);
                setCopied(true);
                window.setTimeout(() => setCopied(false), 1400);
              }}
            >
              {copied ? "Copié" : "Copier"}
            </button>
          </div>
          <pre className="json-viewer">{json}</pre>
        </Card>
      </div>

      {publicErrors.length ? (
        <div style={{ marginTop: 16 }}>
          <Card>
            <h3>Points à vérifier</h3>
            <ul>{publicErrors.map((item) => <li key={item}>{item}</li>)}</ul>
          </Card>
        </div>
      ) : null}
    </PageMotion>
  );
}
