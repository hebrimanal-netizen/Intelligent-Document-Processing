import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import type { ReactNode } from "react";
import { statusLabel, statusTone } from "../lib/format";
import { useAppState } from "../context/AppState";

export function PageMotion({ children }: { children: ReactNode }) {
  const reduce = useReducedMotion();
  return (
    <motion.div
      initial={reduce ? false : { opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      exit={reduce ? undefined : { opacity: 0, y: -6 }}
      transition={{ duration: 0.24, ease: "easeOut" }}
    >
      {children}
    </motion.div>
  );
}

export function Card({ children, className = "" }: { children: ReactNode; className?: string }) {
  const reduce = useReducedMotion();
  return (
    <motion.section
      className={`card ${className}`}
      initial={reduce ? false : { opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.22 }}
    >
      {children}
    </motion.section>
  );
}

export function StatCard({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <Card className="stat-card">
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {hint ? <div className="hint">{hint}</div> : null}
    </Card>
  );
}

export function Badge({ value }: { value: string | null | undefined }) {
  return <span className={`badge ${statusTone(value)}`}>{statusLabel(value)}</span>;
}

export function CategoryBadge({ value }: { value: string | null | undefined }) {
  const refused = (value || "").toLowerCase() === "unknown";
  return <span className={`badge ${refused ? "bad" : "neutral"}`}>{categorySafe(value)}</span>;
}

function categorySafe(value: string | null | undefined): string {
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

export function Skeleton({ height = 18 }: { height?: number }) {
  return <div className="skeleton" style={{ height }} />;
}

export function EmptyState({ title, detail }: { title: string; detail: string }) {
  return (
    <div className="empty">
      <strong>{title}</strong>
      <p>{detail}</p>
    </div>
  );
}

export function Banner({
  tone,
  children,
  action,
}: {
  tone: "ok" | "warn" | "error";
  children: ReactNode;
  action?: ReactNode;
}) {
  return (
    <div className={`banner ${tone}`}>
      <div>{children}</div>
      {action}
    </div>
  );
}

export function ToastStack() {
  const { toasts, dismissToast } = useAppState();
  const reduce = useReducedMotion();
  return (
    <div className="toast-stack">
      <AnimatePresence>
        {toasts.map((toast) => (
          <motion.button
            key={toast.id}
            className="toast"
            initial={reduce ? false : { opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            exit={reduce ? undefined : { opacity: 0, y: 8 }}
            onClick={() => dismissToast(toast.id)}
          >
            <strong>{toast.title}</strong>
            {toast.detail ? <div className="muted">{toast.detail}</div> : null}
          </motion.button>
        ))}
      </AnimatePresence>
    </div>
  );
}

export function Modal({
  open,
  title,
  children,
  onClose,
}: {
  open: boolean;
  title: string;
  children: ReactNode;
  onClose: () => void;
}) {
  const reduce = useReducedMotion();
  return (
    <AnimatePresence>
      {open ? (
        <motion.div className="modal-backdrop" initial={reduce ? false : { opacity: 0 }} animate={{ opacity: 1 }} exit={reduce ? undefined : { opacity: 0 }} onClick={onClose}>
          <motion.div
            className="modal"
            initial={reduce ? false : { opacity: 0, y: 16, scale: 0.98 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            exit={reduce ? undefined : { opacity: 0, y: 10 }}
            onClick={(event: { stopPropagation: () => void }) => event.stopPropagation()}
          >
            <div className="row">
              <h3>{title}</h3>
              <span className="spacer" />
              <button className="ghost-btn" onClick={onClose}>
                Fermer
              </button>
            </div>
            {children}
          </motion.div>
        </motion.div>
      ) : null}
    </AnimatePresence>
  );
}

export function Pagination({
  page,
  pages,
  total,
  onPage,
}: {
  page: number;
  pages: number;
  total: number;
  onPage: (page: number) => void;
}) {
  return (
    <div className="pager">
      <button className="ghost-btn" disabled={page <= 1} onClick={() => onPage(page - 1)}>
        Précédent
      </button>
      <span className="muted">
        Page {page} / {pages} · {total} élément{total > 1 ? "s" : ""}
      </span>
      <button className="ghost-btn" disabled={page >= pages} onClick={() => onPage(page + 1)}>
        Suivant
      </button>
    </div>
  );
}
