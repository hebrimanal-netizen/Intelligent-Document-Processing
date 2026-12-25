export function formatBytes(bytes: number | null | undefined): string {
  if (bytes == null || Number.isNaN(bytes)) return "—";
  if (bytes < 1024) return `${bytes} o`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} Ko`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} Mo`;
}

export function formatDate(value: string | null | undefined): string {
  if (!value) return "—";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("fr-FR", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(date);
}

export function categoryLabel(value: string | null | undefined): string {
  switch ((value || "").toLowerCase()) {
    case "invoice":
      return "Facture";
    case "contract":
      return "Contrat";
    case "form":
      return "Formulaire";
    case "administrative":
      return "Document administratif";
    case "unknown":
      return "Refus de classification";
    default:
      return value || "Non classé";
  }
}

export function statusLabel(value: string | null | undefined): string {
  switch ((value || "").toLowerCase()) {
    case "processed":
      return "Traité";
    case "partial":
      return "Partiel";
    case "failed":
      return "Échec";
    case "pending":
    case "queued":
    case "uploaded":
      return "En attente";
    case "processing":
      return "En cours";
    case "pending_review":
      return "À vérifier";
    case "validated":
      return "Validé";
    case "flagged":
      return "Signalé";
    case "rejected":
      return "Rejeté";
    default:
      return value || "Non fourni";
  }
}

export function statusTone(value: string | null | undefined): "ok" | "warn" | "bad" | "neutral" {
  switch ((value || "").toLowerCase()) {
    case "processed":
    case "validated":
      return "ok";
    case "partial":
    case "pending":
    case "queued":
    case "uploaded":
    case "processing":
    case "pending_review":
      return "warn";
    case "failed":
    case "flagged":
    case "rejected":
    case "unknown":
      return "bad";
    default:
      return "neutral";
  }
}

export function displayValue(value: unknown): string {
  if (value == null) return "Non renseigné (null)";
  if (Array.isArray(value)) {
    if (!value.length) return "[]";
    return value.map((item) => displayValue(item)).join(", ");
  }
  if (typeof value === "object") return JSON.stringify(value);
  return String(value);
}

export function eventLabel(value: string | null | undefined): string {
  switch ((value || "").toLowerCase()) {
    case "uploaded":
      return "Document importé";
    case "processing_started":
      return "Traitement démarré";
    case "processed":
      return "Traitement terminé";
    case "archived":
      return "Archivé";
    case "classified_filed":
      return "Classé";
    case "signaled":
      return "Signalé";
    case "auto_validation":
      return "Contrôle automatique";
    case "human_review":
      return "Décision humaine";
    case "reprocessed":
      return "Retraité";
    default:
      return value || "Événement";
  }
}

export function notificationKindLabel(value: string | null | undefined): string {
  switch ((value || "").toLowerCase()) {
    case "signal":
      return "Signalement";
    case "human_review":
      return "Revue humaine";
    case "workflow":
      return "Workflow";
    default:
      return value || "Notification";
  }
}

export function meanOcrConfidence(pages: Array<{ mean_confidence?: number | null; lines?: Array<{ confidence?: number }> }> | undefined): number | null {
  if (!pages?.length) return null;
  const values: number[] = [];
  for (const page of pages) {
    if (typeof page.mean_confidence === "number") {
      values.push(page.mean_confidence);
      continue;
    }
    for (const line of page.lines ?? []) {
      if (typeof line.confidence === "number") values.push(line.confidence);
    }
  }
  if (!values.length) return null;
  return values.reduce((sum, item) => sum + item, 0) / values.length;
}
