import { useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { ENGINE_ALLOWED_SUFFIXES, ENGINE_MAX_FILE_MB } from "../api/config";
import { uploadAndProcess } from "../api/documents";
import { Banner, Card, PageMotion } from "../components/ui";
import { Icons } from "../components/icons";
import { useAppState } from "../context/AppState";
import { formatBytes } from "../lib/format";
import { publicMessage } from "../lib/publicMessage";
import { pipelineSteps, realProgress } from "../lib/pipeline";
import type { DocumentRecord } from "../types/idp";

function suffixOf(name: string): string {
  const index = name.lastIndexOf(".");
  return index >= 0 ? name.slice(index).toLowerCase() : "";
}

export function ImportPage() {
  const { capabilities, rememberDocument, pushToast, refreshDocuments } = useAppState();
  const navigate = useNavigate();
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [drag, setDrag] = useState(false);
  const [busy, setBusy] = useState(false);
  const [uploadRatio, setUploadRatio] = useState<number | null>(null);
  const [live, setLive] = useState<DocumentRecord | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [ocrEngine, setOcrEngine] = useState("easyocr");

  const previewKind = useMemo(() => {
    if (!file) return null;
    if (file.type.startsWith("image/")) return "image";
    if (file.type === "application/pdf" || file.name.toLowerCase().endsWith(".pdf")) return "pdf";
    return "none";
  }, [file]);

  const steps = pipelineSteps(live, busy && uploadRatio != null && uploadRatio < 1);
  const progress = realProgress(steps);

  function clearFile() {
    setFile(null);
    setPreview((current) => {
      if (current) URL.revokeObjectURL(current);
      return null;
    });
    setError(null);
    setUploadRatio(null);
    setLive(null);
  }

  function accept(next: File | undefined) {
    if (!next) return;
    const suffix = suffixOf(next.name);
    if (!ENGINE_ALLOWED_SUFFIXES.includes(suffix as (typeof ENGINE_ALLOWED_SUFFIXES)[number])) {
      setError(`Format ${suffix || "inconnu"} refusé. Formats acceptés : ${ENGINE_ALLOWED_SUFFIXES.join(", ")}.`);
      return;
    }
    if (next.size > ENGINE_MAX_FILE_MB * 1024 * 1024) {
      setError(`Fichier trop volumineux. Limite : ${ENGINE_MAX_FILE_MB} Mo.`);
      return;
    }
    setError(null);
    setFile(next);
    setPreview((current) => {
      if (current) URL.revokeObjectURL(current);
      return URL.createObjectURL(next);
    });
  }

  async function start() {
    if (!file || !capabilities) return;
    if (!capabilities.upload) {
      const message = capabilities.online
        ? "Le service est joignable, mais l'import n'est pas disponible."
        : "Impossible de lancer le traitement : le service n'est pas disponible.";
      setError(message);
      pushToast({ tone: "bad", title: "Traitement non lancé", detail: message });
      return;
    }
    setBusy(true);
    setError(null);
    setUploadRatio(0);
    try {
      const document = await uploadAndProcess(capabilities, file, setUploadRatio, setLive, ocrEngine);
      rememberDocument(document);
      await refreshDocuments();
      pushToast({ tone: "ok", title: "Résultat reçu", detail: document.sourceName });
      navigate(`/documents/${document.id}`);
    } catch (err) {
      const message = publicMessage(err instanceof Error ? err.message : "Le traitement a échoué.", "Le traitement a échoué.");
      setError(message);
      pushToast({ tone: "bad", title: "Échec du traitement", detail: message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <PageMotion>
      <div className="page-head">
        <div className="kicker">Importation</div>
        <h1>Déposer un document, puis suivre le pipeline réel</h1>
        <p>Formats et taille suivent les règles du serveur : PDF, JPG, JPEG, PNG, 20 Mo. Aucune étape n'est simulée.</p>
      </div>

      {!capabilities?.upload ? (
        <Banner tone="warn">L'import n'est pas disponible pour le moment. L'aperçu local reste utilisable.</Banner>
      ) : null}

      <div className="grid two-col">
        <Card>
          <div
            className={`dropzone ${drag ? "active" : ""}`}
            onDragOver={(event) => { event.preventDefault(); setDrag(true); }}
            onDragLeave={() => setDrag(false)}
            onDrop={(event) => { event.preventDefault(); setDrag(false); accept(event.dataTransfer.files[0]); }}
          >
            <div className="drop-icon" aria-hidden="true"><Icons.upload /></div>
            <h3>Déposez un document</h3>
            <p className="muted">PDF, JPG, JPEG ou PNG · 20 Mo maximum</p>
            <label className="primary-btn" style={{ marginTop: 12 }}>
              Sélectionner un fichier
              <input type="file" hidden accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png" onChange={(event) => accept(event.target.files?.[0])} />
            </label>
          </div>

          {file ? (
            <div style={{ marginTop: 16 }}>
              <div className="row">
                <strong>{file.name}</strong>
                <span className="muted">{suffixOf(file.name)}</span>
                <span className="muted">{formatBytes(file.size)}</span>
                <button className="ghost-btn" disabled={busy} onClick={clearFile}>Retirer</button>
              </div>
              <div className="preview-box" style={{ marginTop: 12 }}>
                {previewKind === "image" && preview ? <img src={preview} alt={file.name} /> : null}
                {previewKind === "pdf" && preview ? <iframe title="Aperçu PDF" src={preview} /> : null}
              </div>
              {uploadRatio != null ? (
                <div style={{ marginTop: 12 }}>
                  <div className="muted">Envoi réel : {Math.round(uploadRatio * 100)} %</div>
                  <div className="progress"><span style={{ width: `${Math.round(uploadRatio * 100)}%` }} /></div>
                </div>
              ) : null}
              <div className="row" style={{ marginTop: 14 }}>
                <label>
                  Mode de lecture
                  <select value={ocrEngine} disabled={busy} onChange={(event) => setOcrEngine(event.target.value)} style={{ marginLeft: 8 }}>
                    <option value="easyocr">Lecture standard</option>
                    <option value="tesseract">Lecture alternative</option>
                    <option value="paddleocr">Lecture complémentaire</option>
                  </select>
                </label>
                <button className="primary-btn" disabled={busy} onClick={() => void start()}>
                  {busy ? "Traitement en cours…" : "Lancer le traitement"}
                </button>
              </div>
              <p className="muted">La lecture standard est utilisée par défaut.</p>
            </div>
          ) : null}
          {error ? <p style={{ color: "var(--bad)" }}>{error}</p> : null}
        </Card>

        <Card>
          <h3>Processus d'analyse</h3>
          <p className="muted">Les étapes ne passent à « terminé » que lorsque le serveur fournit l'état ou le résultat correspondant.</p>
          <div className={`progress ${busy && progress == null ? "indeterminate" : ""}`} style={{ margin: "12px 0 16px" }}>
            <span style={{ width: `${progress ?? 0}%` }} />
          </div>
          <div className="steps">
            {steps.map((step, index) => (
              <div key={step.id} className={`step ${step.state}`}>
                <div className="dot">{index + 1}</div>
                <div>
                  <strong>{step.label}</strong>
                  <div className="muted">{step.detail}</div>
                </div>
              </div>
            ))}
          </div>
          {live?.logs.length ? (
            <div style={{ marginTop: 16 }}>
              <h3>Journal serveur</h3>
              {live.logs.map((item) => (
                <p key={`${item.event}-${item.created_at}`} className="muted">{item.event} · {item.detail || "sans détail"}</p>
              ))}
            </div>
          ) : null}
        </Card>
      </div>
    </PageMotion>
  );
}
