import { create } from "zustand";

const TOKEN_KEY = "architecture_ai_token";

interface AuthState {
  token: string | null;
  email: string | null;
  setAuth: (token: string, email: string) => void;
  logout: () => void;
}

export const useAuth = create<AuthState>((set) => ({
  token: localStorage.getItem(TOKEN_KEY),
  email: localStorage.getItem(TOKEN_KEY + "_email"),
  setAuth: (token, email) => {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(TOKEN_KEY + "_email", email);
    set({ token, email });
  },
  logout: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(TOKEN_KEY + "_email");
    set({ token: null, email: null });
  },
}));

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

/** Clear stored auth without a React import (used by the API client on 401). */
export function clearAuth(): void {
  useAuth.getState().logout();
}
