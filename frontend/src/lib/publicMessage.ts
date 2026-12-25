const TECHNICAL =
  /[A-Za-z]:\\|(?:^|[\s"'`(])\/(?:Users|home|var|tmp|opt)\/|F:\\|idp-envs|Tesseract-OCR|paddleocr|tesseract|easyocr|layoutlm|donut|qwen|ollama|tf-?idf|executed\s*=\s*(?:false|true)|not installed|n'est pas install|interpreteur|interpréteur|standalone|encodeur gel|non intégré|non integre|POST \/api\/|GET \/api\/|uvicorn|celery|redis|mongodb/i;

export function publicMessage(value: string | null | undefined, fallback = "Le traitement n'a pas pu être terminé. Une vérification humaine est recommandée."): string {
  const text = (value || "").trim();
  if (!text) return "";
  if (TECHNICAL.test(text)) return fallback;
  return text;
}

const NOTICE_LABELS: Record<string, string> = {
  missing_fields: "champs manquants",
  inconsistencies: "incohérences",
  duplicate: "doublon possible",
  pending_review: "à valider",
  unknown: "classification non confirmée",
  failed: "échec de traitement",
};

export function publicNotice(value: string | null | undefined): string {
  const text = (value || "").trim();
  if (!text) return "";
  const parts = text.split(/[;|,]/).map((item) => item.trim()).filter(Boolean);
  if (parts.length && parts.every((item) => NOTICE_LABELS[item] || /^[a-z_]+$/.test(item))) {
    return parts.map((item) => NOTICE_LABELS[item] || "point à vérifier").join(", ");
  }
  return publicMessage(text, "Un document nécessite votre attention.");
}

export function publicMessages(values: Array<string | null | undefined> | undefined): string[] {
  if (!values?.length) return [];
  const cleaned = values.map((item) => publicMessage(item)).filter(Boolean);
  return [...new Set(cleaned)];
}

const HIDDEN_KEYS = new Set([
  "unexecuted_components",
  "models_used",
  "document_analysis",
  "business_prediction",
  "business_score",
  "business_threshold",
  "business_used_for_decision",
  "business_model_version",
  "ocr_engine",
  "classification_llm",
  "bbox",
  "engine",
  "executed",
  "yake_file",
  "yake_path",
  "model",
  "source",
  "model_version",
  "reason",
  "business_classifier",
  "invoice_trained",
  "invoice_is_trained_class",
  "diagnostic_label",
  "checkpoint_sha256",
  "used_for_decision",
  "routing",
  "raw_llm_output",
  "ocr_comparison",
  "business_accepted",
  "business_accepted_raw",
]);

export function publicResultView(value: unknown): unknown {
  if (Array.isArray(value)) return value.map((item) => publicResultView(item));
  if (!value || typeof value !== "object") {
    return value;
  }
  const output: Record<string, unknown> = {};
  for (const [key, item] of Object.entries(value as Record<string, unknown>)) {
    if (HIDDEN_KEYS.has(key)) continue;
    if (key === "errors" && Array.isArray(item)) {
      output[key] = publicMessages(item.map((entry) => String(entry)));
      continue;
    }
    if ((key === "error_message" || key === "detail") && typeof item === "string") {
      const cleaned = publicMessage(item, "");
      if (!cleaned) continue;
      output[key] = cleaned;
      continue;
    }
    output[key] = publicResultView(item);
  }
  return output;
}
