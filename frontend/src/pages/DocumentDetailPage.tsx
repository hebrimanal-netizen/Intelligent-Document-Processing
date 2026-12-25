import { useEffect, useMemo, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { downloadUrl, originalUrl, reprocessDocument, reviewDocument } from "../api/documents";
import { fetchTask, runDonut, runLayoutLMv3, type ModelRunResult } from "../api/models";
import { keywordsOf } from "../api/normalize";
import { fetchDocumentWorkflow, runDocumentWorkflow, type DocumentWorkflow } from "../api/workflows";
import { ExtractionPanel } from "../components/ExtractionPanel";
import { OcrPreview } from "../components/OcrPreview";
import { Badge, Banner, Card, CategoryBadge, EmptyState, PageMotion, Skeleton } from "../components/ui";
import { useAppState } from "../context/AppState";
import { useRemoteDocument } from "../hooks/useRemoteDocument";
import { FIELD_LABELS } from "../lib/fields";
import { categoryLabel, eventLabel, formatBytes, formatDate, meanOcrConfidence } from "../lib/format";
import { publicMessage, publicMessages, publicResultView } from "../lib/publicMessage";
import { repairText } from "../lib/text";

const TABS = [
  { id: "dossier", label: "Dossier" },
  { id: "ocr", label: "OCR" },
  { id: "extract", label: "Extraction" },
  { id: "workflow", label: "Workflow" },
  { id: "json", label: "JSON" },
  { id: "journal", label: "Journal" },
] as const;

export function DocumentDetailPage() {
  const { id } = useParams();
  const { capabilities, rememberDocument, pushToast } = useAppState();
  const { document, state, error } = useRemoteDocument(id, false);
  const [tab, setTab] = useState<(typeof TABS)[number]["id"]>("dossier");
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);
  const [copied, setCopied] = useState(false);
  const [workflow, setWorkflow] = useState<DocumentWorkflow | null>(null);
  const [layoutResult, setLayoutResult] = useState<ModelRunResult | null>(null);
  const [donutResult, setDonutResult] = useState<ModelRunResult | null>(null);

  const result = document?.result;
  const keywords = keywordsOf(result ?? null);
  const category = result?.classification?.displayed_category || result?.classification?.final_document_type || result?.document_type || document?.category || "unknown";
  const refused = category === "unknown" || Boolean(document?.classificationRefused);
  const ocrConfidence = meanOcrConfidence(result?.ocr?.pages);
  const preview = document && capabilities ? originalUrl(capabilities, document.id) : null;
  const download = document && capabilities ? downloadUrl(capabilities, document.id) : null;
  const json = useMemo(() => JSON.stringify(publicResultView(document?.raw ?? result ?? {}), null, 2), [document, result]);
  const isPdf = (document?.mimeType || "").includes("pdf") || Boolean(document?.sourceName.toLowerCase().endsWith(".pdf"));
  const publicErrors = publicMessages(result?.errors);
  const publicErrorMessage = publicMessage(document?.errorMessage);

  useEffect(() => {
    if (!document?.id) return;
    let cancelled = false;
    fetchDocumentWorkflow(document.id)
      .then((payload) => {
        if (!cancelled) setWorkflow(payload);
      })
      .catch(() => {
        if (!cancelled) setWorkflow(null);
      });
    return () => {
      cancelled = true;
    };
  }, [document?.id, document?.workflowStatus]);

  async function decide(status: "validated" | "rejected" | "pending_review") {
    if (!document || !capabilities) return;
    setBusy(true);
    try {
      const next = await reviewDocument(capabilities, document.id, status, comment);
      rememberDocument(next);
      pushToast({ tone: "ok", title: "Décision enregistrée", detail: status === "validated" ? "Document validé" : status === "rejected" ? "Document rejeté" : "Document à vérifier" });
    } catch (err) {
      pushToast({ tone: "bad", title: "Décision refusée", detail: err instanceof Error ? err.message : "Erreur serveur" });
    } finally {
      setBusy(false);
    }
  }

  async function reprocess() {
    if (!document) return;
    const confirmed = window.confirm(
      "Retraiter ce document ? L'ancienne version, les corrections humaines et la décision validée ou rejetée seront conservées.",
    );
    if (!confirmed) return;
    setBusy(true);
    try {
      if (!capabilities) throw new Error("Le serveur n'est pas disponible.");
      const next = await reprocessDocument(capabilities, document.id);
      rememberDocument(next);
      pushToast({ tone: "ok", title: "Retraitement demandé", detail: "L'ancienne version reste enregistrée." });
    } catch (err) {
      pushToast({ tone: "bad", title: "Retraitement refusé", detail: err instanceof Error ? err.message : "Erreur serveur" });
    } finally {
      setBusy(false);
    }
  }

  async function analyzeLayout() {
    if (!document) return;
    setBusy(true);
    try {
      const payload = await runLayoutLMv3(document.id);
      setLayoutResult(payload);
      pushToast({
        tone: payload.executed ? "ok" : "warn",
        title: "Analyse complémentaire",
        detail: payload.executed && payload.predicted ? categoryLabel(String(payload.predicted)) : "L'analyse n'a pas pu être réalisée.",
      });
    } catch (err) {
      pushToast({ tone: "bad", title: "Analyse refusée", detail: publicMessage(err instanceof Error ? err.message : "Erreur serveur", "L'analyse n'a pas pu être réalisée.") });
    } finally {
      setBusy(false);
    }
  }

  async function analyzeDonut() {
    if (!document) return;
    setBusy(true);
    try {
      const queued = await runDonut(document.id);
      if (queued.queued && typeof queued.task_id === "string") {
        let latest: ModelRunResult = queued;
        for (let attempt = 0; attempt < 120; attempt += 1) {
          await new Promise((resolve) => window.setTimeout(resolve, 2000));
          latest = await fetchTask(queued.task_id);
          const state = String(latest.state || latest.status || "");
          if (["SUCCESS", "FAILURE", "REVOKED"].includes(state) || latest.result) break;
        }
        const result = (latest.result && typeof latest.result === "object" ? latest.result : latest) as ModelRunResult;
        setDonutResult({ ...result, task_id: queued.task_id, celery_state: latest.state || latest.status });
        pushToast({
          tone: result.executed ? "ok" : "warn",
          title: "Lecture complémentaire",
          detail: typeof result.text === "string" && result.text.trim() ? "Texte reçu" : "La lecture n'a pas pu être réalisée.",
        });
      } else {
        setDonutResult(queued);
        pushToast({
          tone: queued.executed ? "ok" : "warn",
          title: "Lecture complémentaire",
          detail: typeof queued.text === "string" && queued.text.trim() ? "Texte reçu" : queued.queued ? "Lecture en cours" : "La lecture n'a pas pu être réalisée.",
        });
      }
    } catch (err) {
      pushToast({ tone: "bad", title: "Lecture refusée", detail: publicMessage(err instanceof Error ? err.message : "Erreur serveur", "La lecture n'a pas pu être réalisée.") });
    } finally {
      setBusy(false);
    }
  }

  async function runWorkflow() {
    if (!document) return;
    setBusy(true);
    try {
      await runDocumentWorkflow(document.id);
      const next = await fetchDocumentWorkflow(document.id);
      setWorkflow(next);
      pushToast({ tone: "ok", title: "Workflow exécuté", detail: document.sourceName });
    } catch (err) {
      pushToast({ tone: "bad", title: "Workflow refusé", detail: err instanceof Error ? err.message : "Erreur serveur" });
    } finally {
      setBusy(false);
    }
  }

  if (state === "loading" && !document) {
    return (
      <PageMotion>
        <Card><Skeleton height={28} /><div style={{ height: 12 }} /><Skeleton height={220} /></Card>
      </PageMotion>
    );
  }

  if (!document) {
    return (
      <PageMotion>
        <EmptyState title="Document introuvable" detail={error || "Aucun détail réel n'est disponible pour cet identifiant."} />
      </PageMotion>
    );
  }

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Fiche document</div>
        <h1>{document.sourceName}</h1>
        <p>Aperçu, OCR, catégorie, confiance, extraction, champs manquants et correction humaine, uniquement à partir des réponses du serveur.</p>
      </div>

      <div className="row" style={{ marginBottom: 16 }}>
        <Badge value={document.workflowStatus || document.processingStatus} />
        <CategoryBadge value={category} />
        <span className="muted">{formatBytes(document.sizeBytes)} · {formatDate(document.createdAt)}</span>
        <span className="spacer" />
        <Link className="ghost-btn" to={`/results/${document.id}`}>Résultats IA</Link>
        {download ? <a className="ghost-btn" href={download}>Télécharger JSON</a> : null}
        {document.processedAt ? (
          <button className="ghost-btn" disabled={busy} onClick={() => void reprocess()}>Retraiter</button>
        ) : null}
        <button className="ghost-btn" disabled={busy} onClick={() => void runWorkflow()}>Exécuter le workflow</button>
        <button className="ghost-btn" disabled={busy} onClick={() => void analyzeLayout()}>Analyse complémentaire</button>
        <button className="ghost-btn" disabled={busy} onClick={() => void analyzeDonut()}>Lecture complémentaire</button>
      </div>

      {layoutResult ? (
        <Card>
          <h3>Analyse complémentaire</h3>
          {layoutResult.executed && layoutResult.predicted ? (
            <p>Catégorie proposée : <strong>{categoryLabel(String(layoutResult.predicted))}</strong></p>
          ) : (
            <p className="muted">L'analyse complémentaire n'a pas pu être réalisée pour ce document.</p>
          )}
        </Card>
      ) : null}
      {donutResult ? (
        <Card>
          <h3>Lecture complémentaire</h3>
          {typeof donutResult.text === "string" && donutResult.text.trim() ? (
            <div className="ocr-text">{donutResult.text}</div>
          ) : donutResult.queued ? (
            <p className="muted">La lecture complémentaire est en cours.</p>
          ) : (
            <p className="muted">La lecture complémentaire n'a pas pu être réalisée pour ce document.</p>
          )}
        </Card>
      ) : null}

      {publicErrorMessage ? <Banner tone="error">{publicErrorMessage}</Banner> : null}
      {refused ? (
        <Banner tone="error">La classification n'a pas pu être confirmée. Le document est signalé pour revue humaine.</Banner>
      ) : null}
      {document.processingStatus === "partial" ? (
        <Banner tone="warn">Le traitement est incomplet. Une vérification humaine est recommandée.</Banner>
      ) : null}
      {result?.ocr_quality?.too_noisy ? (
        <Banner tone="warn">
          OCR trop bruité pour être présenté comme fiable
          {typeof result.ocr_quality.score === "number" ? ` (score ${result.ocr_quality.score})` : ""}.
          Les champs absents restent vides. Vérification humaine requise.
        </Banner>
      ) : null}
      {result?.fields_to_verify?.length ? (
        <Banner tone="warn">Champs à vérifier après OCR : {result.fields_to_verify.join(", ")}</Banner>
      ) : null}
      {document.missingFields.length ? (
        <Banner tone="warn">Champs manquants : {document.missingFields.map((key) => FIELD_LABELS[key] || key).join(", ")}</Banner>
      ) : null}
      {document.duplicates?.is_duplicate ? (
        <Banner tone="warn">
          Doublon détecté
          {document.duplicates.same_file.length
            ? ` · même fichier : ${document.duplicates.same_file.map((item) => item.filename).join(", ")}`
            : ""}
          {document.duplicates.same_invoice_number.length
            ? ` · même numéro de facture : ${document.duplicates.same_invoice_number.map((item) => item.filename).join(", ")}`
            : ""}
          .
        </Banner>
      ) : null}

      <div className="tabs">
        {TABS.map((item) => (
          <button key={item.id} className={tab === item.id ? "active" : ""} onClick={() => setTab(item.id)}>
            {item.label}
          </button>
        ))}
      </div>

      {tab === "dossier" ? (
        <div className="grid two-col">
          <Card>
            <h3>Aperçu du document</h3>
            {preview ? (
              <OcrPreview src={preview} alt={document.sourceName} pages={result?.ocr?.pages} isPdf={isPdf} />
            ) : (
              <EmptyState title="Aperçu indisponible" detail="Le fichier original n'est pas disponible pour l'affichage." />
            )}
          </Card>
          <div className="stack">
            <Card>
              <h3>Classification et confiance</h3>
              <p>Catégorie : <strong>{categoryLabel(category)}</strong></p>
              <p>Traitement : <Badge value={document.processingStatus} /></p>
              <p>Validation : <Badge value={document.workflowStatus} /></p>
              <p>Traité le : {formatDate(document.processedAt)}</p>
              {ocrConfidence == null ? (
                <p className="muted">Aucun score de lecture n'est disponible.</p>
              ) : (
                <>
                  <p>Qualité de lecture : <strong>{Math.round(ocrConfidence * 100)} %</strong></p>
                  <div className="confidence-bar"><span style={{ width: `${Math.round(ocrConfidence * 100)}%` }} /></div>
                </>
              )}
              <p className="muted">La catégorie proposée doit être confirmée si le document est signalé.</p>
            </Card>
            <Card>
              <h3>Validation humaine</h3>
              {capabilities?.review ? (
                <div>
                  <textarea className="comment" rows={3} value={comment} onChange={(event) => setComment(event.target.value)} placeholder="Commentaire de revue (optionnel)" />
                  <div className="row" style={{ marginTop: 10 }}>
                    <button className="primary-btn" disabled={busy} onClick={() => void decide("validated")}>Valider</button>
                    <button className="ghost-btn" disabled={busy} onClick={() => void decide("pending_review")}>À vérifier</button>
                    <button className="ghost-btn danger-btn" disabled={busy} onClick={() => void decide("rejected")}>Rejeter</button>
                  </div>
                </div>
              ) : (
                <p className="muted">La décision humaine n'est pas disponible pour le moment.</p>
              )}
            </Card>
          </div>
        </div>
      ) : null}

      {tab === "ocr" ? (
        <Card>
          <h3>Texte OCR</h3>
          <div className="ocr-text">{result?.extracted_text || result?.ocr?.full_text || "Aucun texte OCR renvoyé."}</div>
        </Card>
      ) : null}

      {tab === "extract" ? (
        <div className="grid two-col">
          <Card>
            <h3>Informations extraites et correction</h3>
            <ExtractionPanel
              document={document}
              capabilities={capabilities}
              onSaved={(next) => {
                rememberDocument(next);
                pushToast({ tone: "ok", title: "Correction enregistrée", detail: next.sourceName });
              }}
            />
          </Card>
          <Card>
            <h3>Mots-clés</h3>
            {!keywords?.keywords?.length ? (
              <EmptyState title="Aucun mot-clé" detail="Aucun mot-clé n'a été renvoyé pour ce document." />
            ) : (
              <div className="chips">
                {(keywords.keywords ?? []).map((item) => (
                  <span className="chip" key={`${item.keyword}-${item.score}`}>{item.keyword} · {item.score.toFixed(4)}</span>
                ))}
              </div>
            )}
          </Card>
        </div>
      ) : null}

      {tab === "workflow" ? (
        <Card>
          <h3>Workflow exécuté</h3>
          <p>Catégorie classée : {categoryLabel(category)}</p>
          <p>Statut workflow : <Badge value={document.workflowStatus} /></p>
          <p>Champs manquants : {document.missingFields.length ? document.missingFields.join(", ") : "aucun"}</p>
          {workflow ? (
            <>
              <p className="muted">Historique serveur : {Array.isArray(workflow.history) ? `${workflow.history.length} événement(s)` : "non fourni"}</p>
              {Array.isArray(workflow.history) ? workflow.history.map((item, index) => (
                <p key={`${String(item.event)}-${index}`}><strong>{eventLabel(item.event)}</strong> · {publicMessage(repairText(item.detail), "Événement enregistré.") || "sans détail"} · {formatDate(item.created_at)}</p>
              )) : null}
              {Array.isArray(workflow.human_corrections) && workflow.human_corrections.length ? (
                <p>Corrections humaines : {workflow.human_corrections.length}</p>
              ) : (
                <p className="muted">Aucune correction humaine enregistrée pour ce document.</p>
              )}
            </>
          ) : (
            <p className="muted">L'historique workflow n'a pas encore été renvoyé par l'API.</p>
          )}
        </Card>
      ) : null}

      {tab === "json" ? (
        <Card>
          <div className="row">
            <h3>Résultat JSON</h3>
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
      ) : null}

      {tab === "journal" ? (
        <Card>
          <h3>Journal et erreurs</h3>
          {document.logs.length ? document.logs.map((item) => (
            <p key={`${item.event}-${item.created_at}`}><strong>{eventLabel(item.event)}</strong> · {publicMessage(repairText(item.detail), "Événement enregistré.") || "sans détail"} · {formatDate(item.created_at)}</p>
          )) : <p className="muted">Aucun journal n'est disponible.</p>}
          {publicErrors.length ? (
            <ul>{publicErrors.map((item) => <li key={item}>{item}</li>)}</ul>
          ) : (
            <p className="muted">Aucun point bloquant n'a été signalé.</p>
          )}
        </Card>
      ) : null}
    </PageMotion>
  );
}
