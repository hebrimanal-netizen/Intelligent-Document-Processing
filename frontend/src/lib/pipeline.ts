import type { DocumentRecord } from "../types/idp";

export interface PipelineStep {
  id: string;
  label: string;
  state: "idle" | "active" | "done";
  detail: string;
}

function hasLog(document: DocumentRecord | null, event: string): boolean {
  return Boolean(document?.logs.some((item) => item.event === event));
}

export function pipelineSteps(document: DocumentRecord | null, uploading: boolean): PipelineStep[] {
  const uploaded = Boolean(document) || hasLog(document, "uploaded");
  const started = hasLog(document, "processing_started") || document?.workflowStatus === "processing" || document?.processingStatus === "processing";
  const finished = hasLog(document, "processed") || ["processed", "partial", "failed"].includes(document?.processingStatus || "");
  const result = document?.result;
  const hasOcr = Boolean(result?.extracted_text || result?.ocr?.full_text);
  const hasClass = Boolean(
    result?.classification?.final_document_type ||
      result?.classification?.document_type ||
      (finished && document?.category && document.category !== "unknown"),
  );
  const hasExtract = Boolean(result?.extracted_data && Object.keys(result.extracted_data).length);
  const hasJson = Boolean(result && (result.extracted_data || result.processing_status));

  const mark = (done: boolean, active: boolean): PipelineStep["state"] => (done ? "done" : active ? "active" : "idle");

  return [
    {
      id: "upload",
      label: "Import du document",
      state: mark(uploaded, uploading),
      detail: uploaded ? "Fichier enregistré par le serveur" : uploading ? "Envoi réel en cours" : "En attente du fichier",
    },
    {
      id: "ocr",
      label: "OCR",
      state: mark(hasOcr, started && !hasOcr),
      detail: hasOcr ? "Texte OCR présent dans la réponse" : started ? "Traitement serveur en cours" : "Pas encore fourni",
    },
    {
      id: "classification",
      label: "Classification",
      state: mark(hasClass, started && !hasClass),
      detail:
        result?.classification?.final_document_type === "unknown" || document?.category === "unknown"
          ? "Refus de classification (unknown)"
          : result?.classification?.final_document_type || (hasClass ? document?.category || "Pas encore fournie" : "Pas encore fournie"),
    },
    {
      id: "extract",
      label: "Extraction intelligente",
      state: mark(hasExtract, started && !hasExtract),
      detail: hasExtract ? "Champs structurés reçus" : "Pas encore fournie",
    },
    {
      id: "json",
      label: "Structuration JSON",
      state: mark(hasJson, started && !hasJson),
      detail: hasJson ? "Résultat JSON disponible" : "Pas encore fourni",
    },
    {
      id: "final",
      label: "Résultat final",
      state: mark(finished, started && !finished),
      detail: finished ? `Statut ${document?.processingStatus}` : "En attente de la fin réelle du pipeline",
    },
  ];
}

export function realProgress(steps: PipelineStep[]): number | null {
  if (!steps.some((step) => step.state !== "idle")) return null;
  const done = steps.filter((step) => step.state === "done").length;
  return Math.round((done / steps.length) * 100);
}
