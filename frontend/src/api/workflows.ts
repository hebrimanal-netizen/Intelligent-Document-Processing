import { apiRequest } from "./client";
import { fillPath } from "./discover";

export interface WorkflowSummary {
  executed_in?: string;
  n8n?: boolean;
  celery?: boolean;
  by_category?: Record<string, number>;
  archived?: number;
  signaled?: number;
  validated?: number;
  pending_review?: number;
  unread_notifications?: number;
  archive_root?: string;
  generated_at?: string;
}

export interface NotificationItem {
  id: string;
  document_id?: string | null;
  kind?: string;
  title?: string;
  detail?: string | null;
  acknowledged?: boolean;
  created_at?: string | null;
}

export interface DocumentWorkflow {
  document_id?: string;
  workflow_status?: string;
  document_type?: string;
  human_corrections?: unknown[];
  history?: Array<{ event?: string; detail?: string | null; created_at?: string | null }>;
  archive?: Record<string, unknown>;
}

export async function fetchWorkflowSummary(): Promise<WorkflowSummary> {
  return apiRequest<WorkflowSummary>("/api/workflows/summary");
}

export async function fetchNotifications(includeAcknowledged = false): Promise<{ items: NotificationItem[]; total: number }> {
  const query = includeAcknowledged ? "?include_acknowledged=true" : "";
  return apiRequest<{ items: NotificationItem[]; total: number }>(`/api/notifications${query}`, {}, 60000);
}

export async function acknowledgeNotification(id: string): Promise<unknown> {
  return apiRequest(`/api/notifications/${encodeURIComponent(id)}/ack`, { method: "POST" });
}

export async function fetchDocumentWorkflow(id: string): Promise<DocumentWorkflow> {
  return apiRequest<DocumentWorkflow>(`/api/documents/${encodeURIComponent(id)}/workflow`);
}

export async function runDocumentWorkflow(id: string): Promise<unknown> {
  return apiRequest(fillPath("/api/documents/{document_id}/workflow/run", id), { method: "POST" }, 120000);
}

export async function runProcessedWorkflows(): Promise<unknown> {
  return apiRequest("/api/workflows/run-processed", { method: "POST" }, 180000);
}
