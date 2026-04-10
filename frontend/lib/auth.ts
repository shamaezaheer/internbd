"use client";
/**
 * Client-side auth token management.
 * Tokens are stored in localStorage. The access token is short-lived (60 min);
 * the refresh token is used to silently renew it.
 */
import { refreshToken } from "./api";
import type { TokenResponse } from "./types";

const ACCESS_KEY = "internbd_access";
const REFRESH_KEY = "internbd_refresh";

export function saveTokens(tokens: TokenResponse): void {
  localStorage.setItem(ACCESS_KEY, tokens.access_token);
  localStorage.setItem(REFRESH_KEY, tokens.refresh_token);
}

export function getAccessToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(ACCESS_KEY);
}

export function getRefreshToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem(REFRESH_KEY);
}

export function clearTokens(): void {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
}

export async function tryRefresh(): Promise<string | null> {
  const rt = getRefreshToken();
  if (!rt) return null;
  try {
    const tokens = await refreshToken(rt);
    saveTokens(tokens);
    return tokens.access_token;
  } catch {
    clearTokens();
    return null;
  }
}
