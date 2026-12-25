export const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000").replace(
  /\/$/,
  "",
);

export const API_PROXY_PREFIX = "/api-proxy";

export function requestUrl(path: string): string {
  const normalized = path.startsWith("/") ? path : `/${path}`;
  if (import.meta.env.DEV) {
    return `${API_PROXY_PREFIX}${normalized}`;
  }
  return `${API_BASE_URL}${normalized}`;
}

export const ENGINE_ALLOWED_SUFFIXES = [".pdf", ".jpg", ".jpeg", ".png"] as const;
export const ENGINE_MAX_FILE_MB = 20;
