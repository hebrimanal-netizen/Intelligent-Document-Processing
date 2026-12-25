import { requestUrl } from "./config";

export class ApiError extends Error {
  status: number;
  body: unknown;

  constructor(message: string, status: number, body: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.body = body;
  }
}

async function parseBody(response: Response): Promise<unknown> {
  const text = await response.text();
  if (!text) return null;
  try {
    return JSON.parse(text);
  } catch {
    return text;
  }
}

function detailMessage(body: unknown, status: number): string {
  if (typeof body === "object" && body && "detail" in body) {
    const detail = (body as { detail: unknown }).detail;
    if (typeof detail === "string") return detail;
    if (Array.isArray(detail)) {
      return detail
        .map((item) => (typeof item === "object" && item && "msg" in item ? String((item as { msg: unknown }).msg) : String(item)))
        .join(" · ");
    }
  }
  if (status === 500 || status === 502 || status === 503 || status === 504) {
    return "Le service est injoignable. Réessayez lorsqu'il sera disponible.";
  }
  return `HTTP ${status}`;
}

const SESSION_KEY = "idp-session";

export function readSessionToken(): string | null {
  try {
    return sessionStorage.getItem(SESSION_KEY);
  } catch {
    return null;
  }
}

export function writeSessionToken(token: string | null): void {
  try {
    if (token) sessionStorage.setItem(SESSION_KEY, token);
    else sessionStorage.removeItem(SESSION_KEY);
  } catch {
    /* sessionStorage may be unavailable */
  }
}

function authHeaders(init: RequestInit = {}): Headers {
  const headers = new Headers(init.headers || {});
  const token = readSessionToken();
  if (token && !headers.has("Authorization")) headers.set("Authorization", `Bearer ${token}`);
  return headers;
}

export async function apiRequest<T>(path: string, init: RequestInit = {}, timeoutMs = 20000): Promise<T> {
  const controller = new AbortController();
  const timer = window.setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetch(requestUrl(path), {
      ...init,
      headers: authHeaders(init),
      credentials: "include",
      signal: controller.signal,
    });
    const body = await parseBody(response);
    if (!response.ok) {
      if (response.status === 401 && !path.startsWith("/api/auth/login")) {
        window.dispatchEvent(new Event("idp-unauthorized"));
      }
      throw new ApiError(detailMessage(body, response.status), response.status, body);
    }
    return body as T;
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (error instanceof DOMException && error.name === "AbortError") {
      throw new ApiError("Le serveur n'a pas répondu dans le délai imparti.", 0, null);
    }
    throw new ApiError("Service injoignable. Aucune donnée n'est inventée.", 0, null);
  } finally {
    window.clearTimeout(timer);
  }
}

export function apiUploadWithProgress<T>(
  path: string,
  file: File,
  fields: Record<string, string> = {},
  onProgress?: (ratio: number) => void,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const data = new FormData();
    data.append("file", file);
    for (const [key, value] of Object.entries(fields)) data.append(key, value);

    const xhr = new XMLHttpRequest();
    xhr.open("POST", requestUrl(path));
    xhr.withCredentials = true;
    const token = readSessionToken();
    if (token) xhr.setRequestHeader("Authorization", `Bearer ${token}`);
    xhr.timeout = 10 * 60 * 1000;
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable && onProgress) onProgress(event.loaded / event.total);
    };
    xhr.onload = () => {
      let body: unknown = null;
      try {
        body = xhr.responseText ? JSON.parse(xhr.responseText) : null;
      } catch {
        body = xhr.responseText;
      }
      if (xhr.status >= 200 && xhr.status < 300) {
        resolve(body as T);
        return;
      }
      reject(new ApiError(detailMessage(body, xhr.status), xhr.status, body));
    };
    xhr.onerror = () => reject(new ApiError("Serveur injoignable pendant l'envoi du fichier.", 0, null));
    xhr.ontimeout = () => reject(new ApiError("L'envoi du fichier a dépassé le délai imparti.", 0, null));
    xhr.send(data);
  });
}
