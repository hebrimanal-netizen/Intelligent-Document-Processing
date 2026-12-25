import { useEffect, useState } from "react";
import { AnimatePresence, useReducedMotion } from "framer-motion";
import { Navigate, Route, Routes, useLocation } from "react-router-dom";
import { Ambient } from "./components/Ambient";
import { Splash } from "./components/Splash";
import { AppShell } from "./components/layout/AppShell";
import { useAppState } from "./context/AppState";
import { useAuth } from "./context/AuthContext";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { ArchivesPage } from "./pages/ArchivesPage";
import { AutomationPage } from "./pages/AutomationPage";
import { ClassificationPage } from "./pages/ClassificationPage";
import { DashboardPage } from "./pages/DashboardPage";
import { DocumentDetailPage } from "./pages/DocumentDetailPage";
import { DocumentsPage } from "./pages/DocumentsPage";
import { ExtractionPage } from "./pages/ExtractionPage";
import { ImportPage } from "./pages/ImportPage";
import { LoginPage } from "./pages/LoginPage";
import { ResultsIndexPage } from "./pages/ResultsIndexPage";
import { ResultsPage } from "./pages/ResultsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { ValidationPage } from "./pages/ValidationPage";

export default function App() {
  const location = useLocation();
  const { backendState } = useAppState();
  const { user, ready } = useAuth();
  const reduce = useReducedMotion();
  const [splash, setSplash] = useState(true);

  useEffect(() => {
    if (!ready) return;
    const delay = reduce ? 0 : backendState === "loading" ? 900 : 520;
    const timer = window.setTimeout(() => setSplash(false), delay);
    return () => window.clearTimeout(timer);
  }, [backendState, reduce, ready]);

  return (
    <>
      <Ambient />
      <AnimatePresence>{splash || !ready ? <Splash key="splash" /> : null}</AnimatePresence>
      {!splash && ready && !user ? <LoginPage /> : null}
      {!splash && ready && user ? (
        <Routes location={location}>
          <Route element={<AppShell />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/import" element={<ImportPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/documents/:id" element={<DocumentDetailPage />} />
            <Route path="/classification" element={<ClassificationPage />} />
            <Route path="/extraction" element={<ExtractionPage />} />
            <Route path="/validation" element={<ValidationPage />} />
            <Route path="/automatisation" element={<AutomationPage />} />
            <Route path="/archives" element={<ArchivesPage />} />
            <Route path="/results" element={<ResultsIndexPage />} />
            <Route path="/results/:id" element={<ResultsPage />} />
            <Route path="/analytics" element={<AnalyticsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
            <Route path="/login" element={<Navigate to="/" replace />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Route>
        </Routes>
      ) : null}
    </>
  );
}
