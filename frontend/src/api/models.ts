import { apiRequest } from "./client";

export type ModelRunResult = Record<string, unknown>;

export async function fetchModelStatus(): Promise<ModelRunResult> {
  return apiRequest<ModelRunResult>("/api/models/status");
}

export async function runLayoutLMv3(documentId: string): Promise<ModelRunResult> {
  return apiRequest<ModelRunResult>(`/api/models/layoutlmv3/${documentId}`, { method: "POST" }, 180000);
}

export async function runDonut(documentId: string): Promise<ModelRunResult> {
  return apiRequest<ModelRunResult>(`/api/models/donut/${documentId}`, { method: "POST" }, 30000);
}

export async function fetchTask(taskId: string): Promise<ModelRunResult> {
  return apiRequest<ModelRunResult>(`/api/tasks/${taskId}`);
}
