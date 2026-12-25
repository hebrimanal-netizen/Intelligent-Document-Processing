import { requestUrl } from "./config";
import { apiRequest, apiUploadWithProgress } from "./client";
import { fillPath } from "./discover";
import { normalizeDocument, normalizeDocumentList } from "./normalize";
import type { BackendCapabilities, DocumentRecord, HealthPayload } from "../types/idp";

export async function fetchHealth(capabilities: BackendCapabilities): Promise<HealthPayload> {
  if (!capabilities.health) {
    throw new Error("Le serveur ne déclare aucun endpoint de santé.");
  }
  return apiRequest<HealthPayload>(capabilities.health.path);
}

export async function fetchDocumentList(capabilities: BackendCapabilities): Promise<DocumentRecord[]> {
  if (!capabilities.list) {
    throw new Error("Le serveur ne déclare aucun endpoint de liste des documents.");
  }
  const payload = await apiRequest<unknown>(capabilities.list.path);
  return normalizeDocumentList(payload);
}

export async function fetchDocumentDetail(capabilities: BackendCapabilities, id: string): Promise<DocumentRecord> {
  const endpoint = capabilities.detail ?? capabilities.result;
  if (!endpoint) {
    throw new Error("Le serveur ne déclare aucun endpoint de détail document.");
  }
  const payload = await apiRequest<unknown>(fillPath(endpoint.path, id));
  const document = normalizeDocument(payload, id);
  if (!document) {
    throw new Error("La réponse de détail ne contient pas de résultat exploitable.");
  }
  return document;
}

export async function fetchDocumentResult(capabilities: BackendCapabilities, id: string): Promise<DocumentRecord> {
  if (capabilities.result) {
    const payload = await apiRequest<unknown>(fillPath(capabilities.result.path, id));
    const document = normalizeDocument(payload, id);
    if (document) return document;
  }
  return fetchDocumentDetail(capabilities, id);
}

export async function fetchStats(capabilities: BackendCapabilities): Promise<unknown> {
  if (!capabilities.stats) {
    throw new Error("Le serveur ne déclare aucun endpoint de statistiques.");
  }
  return apiRequest<unknown>(capabilities.stats.path);
}

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => window.setTimeout(resolve, ms));
}

function isTerminal(document: DocumentRecord): boolean {
  const workflow = (document.workflowStatus || "").toLowerCase();
  const processing = (document.processingStatus || "").toLowerCase();
  if (["processing", "uploaded"].includes(workflow)) return false;
  if (processing === "processing") return false;
  return Boolean(document.processedAt) || ["processed", "partial", "failed", "pending_review", "validated", "rejected"].includes(workflow) || ["processed", "partial", "failed"].includes(processing);
}

export async function uploadAndProcess(
  capabilities: BackendCapabilities,
  file: File,
  onUploadProgress?: (ratio: number) => void,
  onDocumentUpdate?: (document: DocumentRecord) => void,
  ocrEngine?: string,
): Promise<DocumentRecord> {
  if (!capabilities.upload && !capabilities.process) {
    throw new Error("Le serveur ne déclare aucun endpoint d'import ou de traitement.");
  }

  let document: DocumentRecord | null = null;

  if (capabilities.upload) {
    const payload = await apiUploadWithProgress<unknown>(
      capabilities.upload.path,
      file,
      { auto_process: "false", wait: "false" },
      onUploadProgress,
    );
    document = normalizeDocument(payload, file.name);
    if (!document) throw new Error("L'upload a réussi, mais la réponse ne contient pas d'identifiant document.");
    onDocumentUpdate?.(document);
  }

  if (capabilities.process && document) {
    const payload = await apiRequest<unknown>(
      `${fillPath(capabilities.process.path, document.id)}?wait=false`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ wait: false, ocr_engine: ocrEngine || "easyocr" }),
      },
      30000,
    );
    document = normalizeDocument(payload, document.id) ?? document;
    onDocumentUpdate?.(document);

    for (let attempt = 0; attempt < 180; attempt += 1) {
      await sleep(1500);
      let latest: DocumentRecord | null = null;
      let lastError: unknown = null;
      for (let retry = 0; retry < 4; retry += 1) {
        try {
          latest = await fetchDocumentDetail(capabilities, document.id);
          lastError = null;
          break;
        } catch (error) {
          lastError = error;
          await sleep(1200);
        }
      }
      if (!latest) {
        throw lastError instanceof Error ? lastError : new Error("Le suivi du traitement a échoué.");
      }
      document = latest;
      onDocumentUpdate?.(latest);
      if (isTerminal(latest)) break;
    }
  } else if (capabilities.upload && document && !capabilities.process) {
    return document;
  } else if (!capabilities.upload && capabilities.process) {
    throw new Error("Le serveur déclare un traitement, mais aucun endpoint d'import.");
  }

  if (!document) throw new Error("Aucun document n'a été renvoyé par le serveur.");
  if (capabilities.result) {
    try {
      return await fetchDocumentResult(capabilities, document.id);
    } catch {
      return document;
    }
  }
  return document;
}

export async function saveFieldCorrections(
  capabilities: BackendCapabilities,
  id: string,
  fields: Array<{ field_name: string; corrected_value: unknown }>,
  comment?: string,
): Promise<DocumentRecord> {
  if (!capabilities.corrections) {
    throw new Error("Le serveur ne déclare aucun endpoint de correction de champs.");
  }
  const payload = await apiRequest<unknown>(fillPath(capabilities.corrections.path, id), {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ fields, comment: comment || null }),
  });
  const document = normalizeDocument(payload, id);
  if (!document) throw new Error("La correction a été envoyée, mais la réponse est illisible.");
  return document;
}

export async function reprocessDocument(
  capabilities: BackendCapabilities,
  id: string,
): Promise<DocumentRecord> {
  const payload = await apiRequest<unknown>(
    `/api/documents/${id}/reprocess?wait=true`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ confirm: true, wait: true }),
    },
    420000,
  );
  const document = normalizeDocument(payload, id);
  if (document) return document;
  return fetchDocumentDetail(capabilities, id);
}

export async function reviewDocument(
  capabilities: BackendCapabilities,
  id: string,
  status: "validated" | "rejected" | "pending_review",
  comment?: string,
): Promise<DocumentRecord> {
  if (!capabilities.review) {
    throw new Error("Le serveur ne déclare aucun endpoint de décision humaine.");
  }
  const payload = await apiRequest<unknown>(fillPath(capabilities.review.path, id), {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ status, comment: comment || null }),
  });
  const document = normalizeDocument(payload, id);
  if (!document) throw new Error("La décision a été envoyée, mais la réponse est illisible.");
  return document;
}

export function downloadUrl(capabilities: BackendCapabilities, id: string): string | null {
  if (!capabilities.download) return null;
  return requestUrl(fillPath(capabilities.download.path, id));
}

export function originalUrl(capabilities: BackendCapabilities, id: string): string | null {
  if (capabilities.original) return requestUrl(fillPath(capabilities.original.path, id));
  if (capabilities.file) return requestUrl(fillPath(capabilities.file.path, id));
  return null;
}

export function fileUrl(capabilities: BackendCapabilities, id: string): string | null {
  if (!capabilities.file) return originalUrl(capabilities, id);
  return requestUrl(fillPath(capabilities.file.path, id));
}
