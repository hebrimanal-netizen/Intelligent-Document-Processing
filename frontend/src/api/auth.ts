import { apiRequest, writeSessionToken } from "./client";

export type UserRole = "admin" | "user";

export interface AuthUser {
  id: string;
  username: string;
  email: string | null;
  role: UserRole;
  is_active: boolean;
  created_at?: string | null;
}

export async function loginRequest(identifier: string, password: string): Promise<{ user: AuthUser; token: string }> {
  const payload = await apiRequest<{ user: AuthUser; token: string }>("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ identifier, password }),
  });
  writeSessionToken(payload.token);
  return payload;
}

export async function logoutRequest(): Promise<void> {
  try {
    await apiRequest("/api/auth/logout", { method: "POST" });
  } finally {
    writeSessionToken(null);
  }
}

export async function fetchMe(): Promise<AuthUser> {
  const payload = await apiRequest<{ user: AuthUser }>("/api/auth/me");
  return payload.user;
}

export async function fetchUsers(): Promise<AuthUser[]> {
  const payload = await apiRequest<{ items: AuthUser[] }>("/api/auth/users");
  return payload.items ?? [];
}

export async function createUser(input: {
  username: string;
  password: string;
  role: UserRole;
  email?: string;
}): Promise<AuthUser> {
  const payload = await apiRequest<{ user: AuthUser }>("/api/auth/users", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(input),
  });
  return payload.user;
}

export async function deleteUser(userId: string): Promise<void> {
  await apiRequest(`/api/auth/users/${encodeURIComponent(userId)}?confirm=true`, {
    method: "DELETE",
  });
}
