import { useEffect, useMemo, useState } from "react";
import { saveFieldCorrections } from "../api/documents";
import { CATEGORY_FIELDS, FIELD_LABELS } from "../lib/fields";
import { displayValue } from "../lib/format";
import type { BackendCapabilities, DocumentRecord } from "../types/idp";
import { Banner, EmptyState } from "./ui";

function stringifyValue(value: unknown): string {
  if (value == null) return "";
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean") return String(value);
  return JSON.stringify(value);
}

function parseValue(raw: string, original: unknown): unknown {
  const trimmed = raw.trim();
  if (!trimmed) return null;
  if (typeof original === "number") {
    const numeric = Number(trimmed.replace(",", "."));
    return Number.isFinite(numeric) ? numeric : trimmed;
  }
  if (Array.isArray(original) || (trimmed.startsWith("[") && trimmed.endsWith("]"))) {
    try {
      return JSON.parse(trimmed);
    } catch {
      return trimmed.split(",").map((item) => item.trim()).filter(Boolean);
    }
  }
  if (original && typeof original === "object") {
    try {
      return JSON.parse(trimmed);
    } catch {
      return trimmed;
    }
  }
  return trimmed;
}

export function ExtractionPanel({
  document,
  capabilities,
  onSaved,
}: {
  document: DocumentRecord;
  capabilities: BackendCapabilities | null;
  onSaved: (document: DocumentRecord) => void;
}) {
  const category = document.result.document_type || document.category;
  const refused = category === "unknown" || document.classificationRefused;
  const schema = CATEGORY_FIELDS[category] ?? Object.keys(document.currentExtractedData);
  const current = document.currentExtractedData;
  const original = document.originalExtractedData;
  const evidence = document.result.field_evidence ?? {};
  const [draft, setDraft] = useState<Record<string, string>>({});
  const [comment, setComment] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const next: Record<string, string> = {};
    for (const key of schema) next[key] = stringifyValue(current[key]);
    setDraft(next);
  }, [document.id, schema.join("|"), JSON.stringify(current)]);

  const dirty = useMemo(
    () => schema.some((key) => stringifyValue(current[key]) !== (draft[key] ?? "")),
    [schema, current, draft],
  );

  async function save() {
    if (!capabilities) return;
    setBusy(true);
    setError(null);
    try {
      const fields = schema
        .filter((key) => stringifyValue(current[key]) !== (draft[key] ?? ""))
        .map((key) => ({
          field_name: key,
          corrected_value: parseValue(draft[key] ?? "", original[key] ?? current[key]),
        }));
      const next = await saveFieldCorrections(capabilities, document.id, fields, comment);
      onSaved(next);
    } catch (err) {
      setError(err instanceof Error ? err.message : "La correction n'a pas été enregistrée.");
    } finally {
      setBusy(false);
    }
  }

  if (refused) {
    return (
      <EmptyState
        title="Refus de classification"
        detail="unknown n'est pas une catégorie métier. Aucun champ structuré n'est inventé pour ce document."
      />
    );
  }

  if (!schema.length) {
    return <EmptyState title="Aucun schéma" detail="Aucun champ structuré n'est défini pour cette catégorie." />;
  }

  return (
    <div>
      <div className="field-grid">
        {schema.map((key) => {
          const missing = document.missingFields.includes(key) || current[key] == null || current[key] === "";
          const field = document.extractedFields.find((item) => item.field_name === key);
          return (
            <div key={key} className={`field ${missing ? "missing" : ""}`}>
              <div className="k">{FIELD_LABELS[key] || key}</div>
              <input
                className="field-input"
                value={draft[key] ?? ""}
                onChange={(event) => setDraft((prev) => ({ ...prev, [key]: event.target.value }))}
                placeholder="null"
              />
              <div className="muted">Valeur initiale : {original[key] == null ? "null" : displayValue(original[key])}</div>
              {field?.corrected ? (
                <div className="muted">Valeur corrigée : {displayValue(field.corrected_value)}</div>
              ) : null}
              {evidence[key] || field?.evidence ? (
                <div className="evidence">Preuve OCR : {evidence[key] || field?.evidence}</div>
              ) : (
                <div className="muted">Aucune preuve d'extraction fournie pour ce champ.</div>
              )}
            </div>
          );
        })}
      </div>
      {capabilities?.corrections ? (
        <div style={{ marginTop: 12 }}>
          <textarea
            className="comment"
            rows={2}
            value={comment}
            onChange={(event) => setComment(event.target.value)}
            placeholder="Commentaire de correction (optionnel)"
          />
          <div className="row" style={{ marginTop: 10 }}>
            <button className="primary-btn" disabled={busy || !dirty} onClick={() => void save()}>
              Enregistrer les corrections
            </button>
          </div>
        </div>
      ) : (
        <Banner tone="warn">La correction des champs n'est pas disponible. Les valeurs restent en lecture seule.</Banner>
      )}
      {error ? <Banner tone="error">{error}</Banner> : null}
      {document.corrections.length ? (
        <div style={{ marginTop: 14 }}>
          <h3>Traçabilité des corrections</h3>
          {document.corrections.map((item) => (
            <p key={`${item.id || item.field_name}-${item.created_at}`}>
              <strong>{FIELD_LABELS[item.field_name] || item.field_name}</strong>
              {" · "}
              {displayValue(item.original_value)} → {displayValue(item.corrected_value)}
              {item.comment ? ` · ${item.comment}` : ""}
            </p>
          ))}
        </div>
      ) : null}
    </div>
  );
}
