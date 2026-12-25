export type DocumentCategory = "invoice" | "contract" | "form" | "administrative" | "unknown";

export type ProcessingStatus = "processed" | "partial" | "failed" | "pending" | "processing" | string;

export interface KeywordItem {
  keyword: string;
  score: number;
}

export interface KeywordsPayload {
  engine?: string;
  language?: string;
  executed?: boolean;
  keywords?: KeywordItem[];
  reason?: string | null;
  yake_file?: string;
}

export interface OcrLine {
  text?: string;
  confidence?: number;
  bbox?: number[][];
}

export interface OcrPage {
  page_number?: number;
  width?: number;
  height?: number;
  text?: string;
  mean_confidence?: number | null;
  lines?: OcrLine[];
}

export interface OcrPayload {
  engine?: string | null;
  page_count?: number;
  full_text?: string;
  pages?: OcrPage[];
  errors?: string[];
}

export interface ClassificationPayload {
  source?: string | null;
  model?: string | null;
  document_type?: string | null;
  raw_llm_output?: string | null;
  final_document_type?: string | null;
  displayed_category?: string | null;
  routing?: string | null;
  invoice_trained?: boolean;
  business_prediction?: string | null;
  business_score?: number | null;
  business_accepted?: boolean;
  business_used_for_decision?: boolean;
  business_threshold?: number | null;
}

export interface ProcessResult {
  document_type?: string;
  source_name?: string;
  extracted_text?: string;
  extracted_data?: Record<string, unknown>;
  document_analysis?: Record<string, unknown>;
  processing_status?: ProcessingStatus;
  errors?: string[];
  ocr?: OcrPayload;
  raw_llm_output?: string | null;
  classification?: ClassificationPayload;
  field_evidence?: Record<string, string>;
  keywords?: KeywordsPayload | KeywordItem[];
  unexecuted_components?: Array<Record<string, unknown>>;
  ocr_comparison?: Record<string, unknown>;
  ocr_quality?: {
    usable?: boolean;
    too_noisy?: boolean;
    score?: number;
    reason?: string | null;
  };
  fields_to_verify?: string[];
  models_used?: {
    ocr_engine?: string | null;
    classification_llm?: string | null;
    business_classifier?: string | null;
    business_classifier_used_for_decision?: boolean;
    invoice_trained?: boolean;
    layoutlm_executed?: boolean;
    layoutlm_status?: string | null;
    donut_executed?: boolean;
    donut_status?: string | null;
    layoutlm_improved_integrated?: boolean;
  };
}

export interface ProcessingLog {
  event: string;
  detail?: string | null;
  created_at?: string | null;
}

export interface ExtractedFieldRecord {
  field_name: string;
  field_value?: unknown;
  original_value?: unknown;
  corrected_value?: unknown;
  is_missing?: boolean;
  evidence?: string | null;
  corrected?: boolean;
}

export interface FieldCorrectionRecord {
  id?: string;
  field_name: string;
  original_value?: unknown;
  corrected_value?: unknown;
  comment?: string | null;
  created_at?: string | null;
}

export interface DocumentRecord {
  id: string;
  sourceName: string;
  createdAt: string | null;
  processedAt: string | null;
  sizeBytes: number | null;
  mimeType: string | null;
  category: string;
  processingStatus: string;
  workflowStatus: string | null;
  errorMessage: string | null;
  missingFields: string[];
  duplicates: {
    is_duplicate: boolean;
    same_file: Array<{ id: string; filename: string }>;
    same_invoice_number: Array<{ id: string; filename: string }>;
  };
  logs: ProcessingLog[];
  result: ProcessResult;
  raw: unknown;
  classificationRefused: boolean;
  extractedFields: ExtractedFieldRecord[];
  corrections: FieldCorrectionRecord[];
  currentExtractedData: Record<string, unknown>;
  originalExtractedData: Record<string, unknown>;
}

export interface EndpointRef {
  method: string;
  path: string;
  operationId?: string;
}

export interface BackendCapabilities {
  online: boolean;
  openapi: boolean;
  baseUrl: string;
  title: string | null;
  version: string | null;
  upload: EndpointRef | null;
  process: EndpointRef | null;
  list: EndpointRef | null;
  detail: EndpointRef | null;
  result: EndpointRef | null;
  stats: EndpointRef | null;
  download: EndpointRef | null;
  original: EndpointRef | null;
  file: EndpointRef | null;
  review: EndpointRef | null;
  corrections: EndpointRef | null;
  correctionHistory: EndpointRef | null;
  health: EndpointRef | null;
  discovered: EndpointRef[];
  message: string;
}

export interface HealthPayload {
  status?: string;
  database?: string;
  ollama?: string;
  pipeline?: string;
  storage?: string;
  ollama_model?: string;
  details?: Record<string, unknown>;
}

export interface DashboardStats {
  total?: number;
  total_documents?: number;
  processed?: number;
  processed_count?: number;
  pending?: number;
  pending_count?: number;
  validated?: number;
  validated_count?: number;
  rejected?: number;
  rejected_count?: number;
  failed?: number;
  flagged?: number;
  by_category?: Record<string, number>;
  official_categories?: Record<string, number>;
  unknown_refusals?: number;
  evolution?: Array<Record<string, unknown>>;
  errors?: Record<string, unknown>;
  workflow?: Record<string, number>;
}

export type LoadState = "idle" | "loading" | "success" | "error";
