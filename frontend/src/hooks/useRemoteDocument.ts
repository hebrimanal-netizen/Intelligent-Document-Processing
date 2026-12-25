import { useEffect, useState } from "react";
import { fetchDocumentDetail, fetchDocumentResult } from "../api/documents";
import { useAppState, useVisibleDocuments } from "../context/AppState";
import type { DocumentRecord, LoadState } from "../types/idp";

export function useRemoteDocument(id: string | undefined, preferResult: boolean) {
  const { capabilities, rememberDocument } = useAppState();
  const local = useVisibleDocuments().find((item) => item.id === id) ?? null;
  const [document, setDocument] = useState<DocumentRecord | null>(local);
  const [state, setState] = useState<LoadState>(local ? "success" : "idle");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setDocument(local);
  }, [local]);

  useEffect(() => {
    if (!id) {
      setState("error");
      setError("Identifiant document manquant.");
      return;
    }
    if (!capabilities?.online) {
      if (!local) {
        setState("error");
        setError("Serveur injoignable. Aucun détail n'est inventé.");
      }
      return;
    }
    let cancelled = false;
    setState("loading");
    const loader = preferResult ? fetchDocumentResult : fetchDocumentDetail;
    void loader(capabilities, id)
      .then((next) => {
        if (cancelled) return;
        setDocument(next);
        rememberDocument(next);
        setError(null);
        setState("success");
      })
      .catch((err: unknown) => {
        if (cancelled) return;
        if (!local) {
          setDocument(null);
          setState("error");
          setError(err instanceof Error ? err.message : "Impossible de lire le document.");
        } else {
          setState("success");
        }
      });
    return () => {
      cancelled = true;
    };
  }, [id, capabilities, preferResult, rememberDocument]);

  return { document, state, error };
}
