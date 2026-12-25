import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from "react";
import { ApiError } from "../api/client";
import { fetchMe, loginRequest, logoutRequest, type AuthUser } from "../api/auth";

interface AuthContextValue {
  user: AuthUser | null;
  ready: boolean;
  authAvailable: boolean | null;
  login: (identifier: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [ready, setReady] = useState(false);
  const [authAvailable, setAuthAvailable] = useState<boolean | null>(null);

  const refresh = useCallback(async () => {
    try {
      const next = await fetchMe();
      setUser(next);
      setAuthAvailable(true);
    } catch (error) {
      setUser(null);
      if (error instanceof ApiError && error.status === 404) setAuthAvailable(false);
      else if (error instanceof ApiError && (error.status === 401 || error.status === 0)) setAuthAvailable(error.status === 0 ? null : true);
      else setAuthAvailable(true);
    } finally {
      setReady(true);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  useEffect(() => {
    const onUnauthorized = () => setUser(null);
    window.addEventListener("idp-unauthorized", onUnauthorized);
    return () => window.removeEventListener("idp-unauthorized", onUnauthorized);
  }, []);

  const login = useCallback(async (identifier: string, password: string) => {
    const payload = await loginRequest(identifier, password);
    setUser(payload.user);
    setAuthAvailable(true);
  }, []);

  const logout = useCallback(async () => {
    await logoutRequest();
    setUser(null);
  }, []);

  const value = useMemo(
    () => ({ user, ready, authAvailable, login, logout, refresh }),
    [user, ready, authAvailable, login, logout, refresh],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used within AuthProvider");
  return value;
}
