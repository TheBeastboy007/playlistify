import { create } from "zustand";
import api from "@/services/api";

interface User {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  avatar_url: string | null;
  plan: string;
  is_admin: boolean;
}

export const useAuthStore = create<{
  user: User | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  init: () => Promise<void>;
}>((set) => ({
  user: null,
  isAuthenticated: false,
  init: async () => {
    const token = localStorage.getItem("access_token");
    if (!token) return;
    try {
      const { data } = await api.get("/api/v1/auth/me");
      set({ user: data, isAuthenticated: true });
    } catch {
      localStorage.clear();
    }
  },
  login: async (email, password) => {
    const params = new URLSearchParams();
    params.append("username", email);
    params.append("password", password);
    const { data: tokens } = await api.post("/api/v1/auth/login", params, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
    const { data: user } = await api.get("/api/v1/auth/me");
    set({ user, isAuthenticated: true });
  },
  logout: () => {
    localStorage.clear();
    set({ user: null, isAuthenticated: false });
  },
}));
