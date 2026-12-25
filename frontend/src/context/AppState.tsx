import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { discoverBackend } from "../api/discover";
import { fetchDocumentList, fetchHealth, fetchStats } from "../api/documents";
import type { BackendCapabilities, DocumentRecord, HealthPayload, LoadState } from "../types/idp";
import { useAuth } from "./AuthContext";

export interface ToastItem {
  id: string;
  tone: "ok" | "warn" | "bad" | "info";
  title: string;
  detail?: string;
}

interface AppStateValue {
  capabilities: BackendCapabilities | null;
  backendState: LoadState;
  health: HealthPayload | null;
  documents: DocumentRecord[];
  documentsState: LoadState;
  documentsError: string | null;
  statsPayload: unknown;
  statsState: LoadState;
  statsError: string | null;
  sessionDocuments: DocumentRecord[];
  toasts: ToastItem[];
  refreshBackend: () => Promise<void>;
  refreshDocuments: () => Promise<void>;
  rememberDocument: (document: DocumentRecord) => void;
  pushToast: (toast: Omit<ToastItem, "id">) => void;
  dismissToast: (id: string) => void;
}

const AppStateContext = createContext<AppStateValue | null>(null);

export function AppStateProvider({ children }: { children: ReactNode }) {
  const [capabilities, setCapabilities] = useState<BackendCapabilities | null>(null);
  const [backendState, setBackendState] = useState<LoadState>("loading");
  const [health, setHealth] = useState<HealthPayload | null>(null);
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [documentsState, setDocumentsState] = useState<LoadState>("idle");
  const [documentsError, setDocumentsError] = useState<string | null>(null);
  const [statsPayload, setStatsPayload] = useState<unknown>(null);
  const [statsState, setStatsState] = useState<LoadState>("idle");
  const [statsError, setStatsError] = useState<string | null>(null);
  const [sessionDocuments, setSessionDocuments] = useState<DocumentRecord[]>([]);
  const [toasts, setToasts] = useState<ToastItem[]>([]);
  const { user } = useAuth();

  const pushToast = useCallback((toast: Omit<ToastItem, "id">) => {
    const id = crypto.randomUUID();
    setToasts((current) => [...current, { ...toast, id }]);
    window.setTimeout(() => setToasts((current) => current.filter((item) => item.id !== id)), 4200);
  }, []);

  const dismissToast = useCallback((id: string) => {
    setToasts((current) => current.filter((item) => item.id !== id));
  }, []);

  const refreshDocuments = useCallback(async () => {
    if (!capabilities?.list) {
      setDocuments([]);
      setDocumentsState(capabilities?.online ? "error" : "idle");
      setDocumentsError(
        capabilities?.online
          ? "Le service est joignable, mais la liste des documents n'est pas disponible."
          : "Aucun historique serveur n'est disponible.",
      );
      return;
    }
    setDocumentsState("loading");
    try {
      const list = await fetchDocumentList(capabilities);
      setDocuments(list);
      setDocumentsError(null);
      setDocumentsState("success");
    } catch (error) {
      setDocuments([]);
      setDocumentsState("error");
      setDocumentsError(error instanceof Error ? error.message : "Impossible de lire les documents.");
    }
  }, [capabilities]);

  const refreshStats = useCallback(async () => {
    if (!capabilities?.stats) {
      setStatsPayload(null);
      setStatsState(capabilities?.online ? "error" : "idle");
      setStatsError(
        capabilities?.online
          ? "Les statistiques ne sont pas disponibles pour le moment."
          : "Les statistiques serveur sont indisponibles.",
      );
      return;
    }
    setStatsState("loading");
    try {
      setStatsPayload(await fetchStats(capabilities));
      setStatsError(null);
      setStatsState("success");
    } catch (error) {
      setStatsPayload(null);
      setStatsState("error");
      setStatsError(error instanceof Error ? error.message : "Impossible de lire les statistiques.");
    }
  }, [capabilities]);

  const refreshHealth = useCallback(async () => {
    if (!capabilities?.health) {
      setHealth(null);
      return;
    }
    try {
      setHealth(await fetchHealth(capabilities));
    } catch {
      setHealth(null);
    }
  }, [capabilities]);

  const refreshBackend = useCallback(async () => {
    setBackendState("loading");
    const next = await discoverBackend();
    setCapabilities(next);
    setBackendState(next.online ? "success" : "error");
  }, []);

  useEffect(() => {
    void refreshBackend();
  }, [refreshBackend]);

  useEffect(() => {
    if (!capabilities) return;
    void refreshHealth();
    if (!user) {
      setDocuments([]);
      setStatsPayload(null);
      return;
    }
    void refreshDocuments();
    void refreshStats();
  }, [capabilities, user, refreshDocuments, refreshStats, refreshHealth]);

  const rememberDocument = useCallback((document: DocumentRecord) => {
    setSessionDocuments((current) => [document, ...current.filter((item) => item.id !== document.id)]);
    setDocuments((current) => [document, ...current.filter((item) => item.id !== document.id)]);
  }, []);

  const value = useMemo<AppStateValue>(
    () => ({
      capabilities,
      backendState,
      health,
      documents,
      documentsState,
      documentsError,
      statsPayload,
      statsState,
      statsError,
      sessionDocuments,
      toasts,
      refreshBackend,
      refreshDocuments,
      rememberDocument,
      pushToast,
      dismissToast,
    }),
    [
      capabilities,
      backendState,
      health,
      documents,
      documentsState,
      documentsError,
      statsPayload,
      statsState,
      statsError,
      sessionDocuments,
      toasts,
      refreshBackend,
      refreshDocuments,
      rememberDocument,
      pushToast,
      dismissToast,
    ],
  );

  return <AppStateContext.Provider value={value}>{children}</AppStateContext.Provider>;
}

export function useAppState(): AppStateValue {
  const value = useContext(AppStateContext);
  if (!value) throw new Error("useAppState must be used within AppStateProvider");
  return value;
}

export function useVisibleDocuments(): DocumentRecord[] {
  const { documents, sessionDocuments } = useAppState();
  const merged = [...sessionDocuments];
  for (const document of documents) {
    if (!merged.some((item) => item.id === document.id)) merged.push(document);
  }
  return merged;
}
