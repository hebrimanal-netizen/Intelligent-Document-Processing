import type {
  DocumentRecord,
  ExtractedFieldRecord,
  FieldCorrectionRecord,
  KeywordItem,
  KeywordsPayload,
  ProcessResult,
  ProcessingLog,
} from "../types/idp";
import { missingFields as missingFieldsFromData } from "../lib/fields";

function asRecord(value: unknown): Record<string, unknown> | null {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : null;
}

function asString(value: unknown): string | null {
  return typeof value === "string" && value.trim() ? value : null;
}

function asNumber(value: unknown): number | null {
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

export function extractProcessResult(payload: unknown): ProcessResult | null {
  const root = asRecord(payload);
  if (!root) return null;
  const nested = asRecord(root.result);
  if (nested) {
    return {
      ...(nested as ProcessResult),
      extracted_text: (nested.extracted_text as string | undefined) ?? (root.extracted_text as string | undefined),
      extracted_data: (nested.extracted_data as Record<string, unknown> | undefined) ?? (root.extracted_data as Record<string, unknown> | undefined),
      keywords: (nested.keywords as ProcessResult["keywords"]) ?? (root.keywords as ProcessResult["keywords"]),
      ocr: (nested.ocr as ProcessResult["ocr"]) ?? (root.ocr as ProcessResult["ocr"]),
      classification: (nested.classification as ProcessResult["classification"]) ?? (root.classification as ProcessResult["classification"]),
      errors: (nested.errors as string[] | undefined) ?? (root.errors as string[] | undefined),
      document_type: (nested.document_type as string | undefined) ?? (root.document_type as string | undefined),
      processing_status: (nested.processing_status as string | undefined) ?? (root.processing_status as string | undefined),
      field_evidence: (nested.field_evidence as Record<string, string> | undefined) ?? (root.field_evidence as Record<string, string> | undefined),
      unexecuted_components: (nested.unexecuted_components as Array<Record<string, unknown>> | undefined) ?? (root.unexecuted_components as Array<Record<string, unknown>> | undefined),
      document_analysis: (nested.document_analysis as Record<string, unknown> | undefined) ?? (root.document_analysis as Record<string, unknown> | undefined),
    };
  }
  if (asRecord(root.data) && ("extracted_text" in (root.data as object) || "document_type" in (root.data as object))) {
    return root.data as ProcessResult;
  }
  if ("extracted_text" in root || "extracted_data" in root || "ocr" in root || "keywords" in root) {
    return root as ProcessResult;
  }
  return null;
}

export function keywordsOf(result: ProcessResult | null): KeywordsPayload | null {
  if (!result?.keywords) return null;
  if (Array.isArray(result.keywords)) {
    return { executed: true, keywords: result.keywords as KeywordItem[] };
  }
  return result.keywords;
}

function asObject(value: unknown): Record<string, unknown> {
  return asRecord(value) ?? {};
}

function extractedFieldsOf(value: unknown): ExtractedFieldRecord[] {
  if (!Array.isArray(value)) return [];
  return value
    .map((item) => asRecord(item))
    .filter((item): item is Record<string, unknown> => Boolean(item && typeof item.field_name === "string"))
    .map((item) => ({
      field_name: String(item.field_name),
      field_value: item.field_value,
      original_value: item.original_value,
      corrected_value: item.corrected_value,
      is_missing: Boolean(item.is_missing),
      evidence: asString(item.evidence),
      corrected: Boolean(item.corrected),
    }));
}

function correctionsOf(value: unknown): FieldCorrectionRecord[] {
  if (!Array.isArray(value)) return [];
  return value
    .map((item) => asRecord(item))
    .filter((item): item is Record<string, unknown> => Boolean(item && typeof item.field_name === "string"))
    .map((item) => ({
      id: asString(item.id) ?? undefined,
      field_name: String(item.field_name),
      original_value: item.original_value,
      corrected_value: item.corrected_value,
      comment: asString(item.comment),
      created_at: asString(item.created_at),
    }));
}

function logsOf(value: unknown): ProcessingLog[] {
  if (!Array.isArray(value)) return [];
  return value
    .map((item) => asRecord(item))
    .filter((item): item is Record<string, unknown> => Boolean(item))
    .map((item) => ({
      event: asString(item.event) || "event",
      detail: asString(item.detail),
      created_at: asString(item.created_at),
    }));
}

export function normalizeDocument(payload: unknown, fallbackId?: string): DocumentRecord | null {
  const root = asRecord(payload);
  const result = extractProcessResult(payload);
  if (!root && !result) return null;
  const source = root ?? {};
  const id =
    asString(source.id) ||
    asString(source.document_id) ||
    asString(source.uuid) ||
    fallbackId ||
    asString(result?.source_name) ||
    crypto.randomUUID();

  const category = asString(source.document_type) || asString(source.category) || result?.document_type || "";
  const extracted =
    (asRecord(source.extracted_data) as Record<string, unknown> | null) ||
    (result?.extracted_data as Record<string, unknown> | undefined);
  const declaredMissing = Array.isArray(source.missing_fields)
    ? source.missing_fields.filter((item): item is string => typeof item === "string")
    : typeof source.missing_fields === "string" && source.missing_fields
      ? [source.missing_fields]
      : [];
  const missing =
    declaredMissing.length || category === "unknown" || !extracted
      ? declaredMissing
      : missingFieldsFromData(category, extracted);

  return {
    id,
    sourceName:
      asString(source.source_name) ||
      asString(source.filename) ||
      asString(source.file_name) ||
      result?.source_name ||
      "document",
    createdAt: asString(source.created_at) || asString(source.uploaded_at) || asString(source.timestamp),
    processedAt: asString(source.processed_at),
    sizeBytes: asNumber(source.size_bytes) || asNumber(source.size) || asNumber(source.file_size),
    mimeType: asString(source.mime_type) || asString(source.content_type),
    category,
    processingStatus:
      asString(source.processing_status) || result?.processing_status || asString(source.status) || "unknown",
    workflowStatus: asString(source.workflow_status) || asString(source.status) || asString(source.decision),
    errorMessage: asString(source.error_message),
    missingFields: missing,
    duplicates: {
      is_duplicate: Boolean((asRecord(source.duplicates) || {}).is_duplicate),
      same_file: Array.isArray((asRecord(source.duplicates) || {}).same_file)
        ? ((asRecord(source.duplicates) || {}).same_file as Array<{ id: string; filename: string }>)
        : [],
      same_invoice_number: Array.isArray((asRecord(source.duplicates) || {}).same_invoice_number)
        ? ((asRecord(source.duplicates) || {}).same_invoice_number as Array<{ id: string; filename: string }>)
        : [],
    },
    logs: logsOf(source.logs),
    result: result ?? {},
    raw: payload,
    classificationRefused: Boolean(source.classification_refused) || (asString(source.document_type) || result?.document_type || "") === "unknown",
    extractedFields: extractedFieldsOf(source.extracted_fields),
    corrections: correctionsOf(source.corrections),
    currentExtractedData: asRecord(source.extracted_data) ?? asObject(result?.extracted_data),
    originalExtractedData: asRecord(source.extracted_data_original) ?? asObject(result?.extracted_data),
  };
}

export function normalizeDocumentList(payload: unknown): DocumentRecord[] {
  if (Array.isArray(payload)) {
    return payload
      .map((item, index) => normalizeDocument(item, `item-${index}`))
      .filter((item): item is DocumentRecord => Boolean(item));
  }
  const root = asRecord(payload);
  if (!root) return [];
  const candidates = [root.items, root.documents, root.results, root.data, root.history];
  for (const candidate of candidates) {
    if (Array.isArray(candidate)) return normalizeDocumentList(candidate);
  }
  const single = normalizeDocument(payload);
  return single ? [single] : [];
}

export function readStatNumber(payload: unknown, keys: string[]): number | null {
  const root = asRecord(payload);
  if (!root) return null;
  for (const key of keys) {
    const value = root[key];
    if (typeof value === "number" && Number.isFinite(value)) return value;
  }
  const nested = asRecord(root.stats) || asRecord(root.data) || asRecord(root.dashboard);
  if (nested) return readStatNumber(nested, keys);
  return null;
}
