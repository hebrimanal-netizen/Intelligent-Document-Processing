import { API_BASE_URL } from "./config";
import { apiRequest } from "./client";
import type { BackendCapabilities, EndpointRef } from "../types/idp";

interface OpenApiSpec {
  info?: { title?: string; version?: string };
  paths?: Record<string, Record<string, OpenApiOperation>>;
}

interface OpenApiOperation {
  operationId?: string;
  requestBody?: { content?: Record<string, unknown> };
}

const EMPTY: BackendCapabilities = {
  online: false,
  openapi: false,
  baseUrl: API_BASE_URL,
  title: null,
  version: null,
  upload: null,
  process: null,
  list: null,
  detail: null,
  result: null,
  stats: null,
  download: null,
  original: null,
  file: null,
  review: null,
  corrections: null,
  correctionHistory: null,
  health: null,
  discovered: [],
  message: "Serveur FastAPI injoignable. Aucun endpoint n'a été inventé.",
};

function find(endpoints: EndpointRef[], method: string, path: string): EndpointRef | null {
  return endpoints.find((item) => item.method === method && item.path === path) ?? null;
}

function scorePath(path: string, tokens: string[]): number {
  const lower = path.toLowerCase();
  return tokens.reduce((score, token) => (lower.includes(token) ? score + 1 : score), 0);
}

function pick(
  endpoints: EndpointRef[],
  method: string,
  tokens: string[],
  extra?: (endpoint: EndpointRef) => boolean,
): EndpointRef | null {
  const ranked = endpoints
    .filter((item) => item.method === method)
    .filter((item) => (extra ? extra(item) : true))
    .map((item) => ({ item, score: scorePath(item.path, tokens) }))
    .filter((entry) => entry.score > 0)
    .sort((a, b) => b.score - a.score);
  return ranked[0]?.item ?? null;
}

function isMultipart(operation: OpenApiOperation | undefined): boolean {
  const content = operation?.requestBody?.content;
  if (!content) return false;
  return Object.keys(content).some((key) => key.includes("multipart"));
}

export async function discoverBackend(): Promise<BackendCapabilities> {
  try {
    const spec = await apiRequest<OpenApiSpec>("/openapi.json", { method: "GET" }, 6000);
    const paths = spec.paths ?? {};
    const operations = new Map<string, OpenApiOperation>();
    const discovered: EndpointRef[] = [];

    for (const [path, methods] of Object.entries(paths)) {
      for (const [method, operation] of Object.entries(methods)) {
        const verb = method.toUpperCase();
        if (!["GET", "POST", "PUT", "PATCH", "DELETE"].includes(verb)) continue;
        discovered.push({ method: verb, path, operationId: operation.operationId });
        operations.set(`${verb} ${path}`, operation);
      }
    }

    const upload =
      find(discovered, "POST", "/api/documents/upload") ||
      pick(discovered, "POST", ["upload"], (endpoint) =>
        isMultipart(operations.get(`${endpoint.method} ${endpoint.path}`)),
      );

    const process =
      find(discovered, "POST", "/api/documents/{document_id}/process") ||
      pick(discovered, "POST", ["process"], (endpoint) => endpoint.path.includes("{"));

    const list = find(discovered, "GET", "/api/documents") || pick(discovered, "GET", ["documents"], (e) => !e.path.includes("{"));
    const detail =
      find(discovered, "GET", "/api/documents/{document_id}") ||
      pick(discovered, "GET", ["documents"], (e) => e.path.includes("{") && !e.path.includes("/result") && !e.path.includes("/file") && !e.path.includes("/original") && !e.path.includes("/download"));
    const result = find(discovered, "GET", "/api/documents/{document_id}/result") || pick(discovered, "GET", ["result"]);
    const stats = find(discovered, "GET", "/api/dashboard/stats") || pick(discovered, "GET", ["stat", "dashboard", "analytics"]);
    const download = find(discovered, "GET", "/api/documents/{document_id}/download") || pick(discovered, "GET", ["download"]);
    const original = find(discovered, "GET", "/api/documents/{document_id}/original") || pick(discovered, "GET", ["original", "preview"]);
    const file = find(discovered, "GET", "/api/documents/{document_id}/file") || pick(discovered, "GET", ["file"]);
    const review = find(discovered, "PATCH", "/api/documents/{document_id}/status") || pick(discovered, "PATCH", ["status"]);
    const corrections =
      find(discovered, "PATCH", "/api/documents/{document_id}/fields") ||
      pick(discovered, "PATCH", ["fields", "correct"]);
    const correctionHistory =
      find(discovered, "GET", "/api/documents/{document_id}/corrections") ||
      pick(discovered, "GET", ["corrections"]);
    const health = find(discovered, "GET", "/api/health") || pick(discovered, "GET", ["health"]);

    return {
      online: true,
      openapi: true,
      baseUrl: API_BASE_URL,
      title: spec.info?.title ?? null,
      version: spec.info?.version ?? null,
      upload,
      process,
      list,
      detail,
      result,
      stats,
      download,
      original,
      file,
      review,
      corrections,
      correctionHistory,
      health,
      discovered,
      message: upload || process
        ? "Serveur détecté via OpenAPI. Seuls les endpoints déclarés sont utilisés."
        : "Serveur détecté, mais aucun endpoint d'import ou de traitement n'est déclaré.",
    };
  } catch {
    try {
      await apiRequest("/docs", { method: "GET" }, 4000);
      return {
        ...EMPTY,
        online: true,
        message: "Un serveur répond, mais /openapi.json est indisponible. Aucun endpoint métier n'est appelé.",
      };
    } catch {
      return EMPTY;
    }
  }
}

export function fillPath(path: string, id: string): string {
  return path.replace(/\{[^}]+\}/, encodeURIComponent(id));
}
