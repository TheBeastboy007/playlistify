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

interface RegisterData {
  email: string;
  username: string;
  password: string;
  full_name?: string;
}

export const useAuthStore = create<{
  user: User | null;
  isAuthenticated: boolean;
  isInitializing: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (data: RegisterData) => Promise<void>;
  completeOAuth: (access: string, refresh: string) => Promise<void>;
  logout: () => void;
  init: () => Promise<void>;
}>((set) => ({
  user: null,
  isAuthenticated: false,
  isInitializing: true,
  init: async () => {
    const token = localStorage.getItem("access_token");
    if (!token) {
      set({ isInitializing: false });
      return;
    }
    try {
      const { data } = await api.get("/api/v1/auth/me");
      set({ user: data, isAuthenticated: true, isInitializing: false });
    } catch {
      localStorage.clear();
      set({ isInitializing: false });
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
  register: async (data) => {
    await api.post("/api/v1/auth/register", data);
    const params = new URLSearchParams();
    params.append("username", data.email);
    params.append("password", data.password);
    const { data: tokens } = await api.post("/api/v1/auth/login", params, {
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
    });
    localStorage.setItem("access_token", tokens.access_token);
    localStorage.setItem("refresh_token", tokens.refresh_token);
    const { data: user } = await api.get("/api/v1/auth/me");
    set({ user, isAuthenticated: true });
  },
  completeOAuth: async (access, refresh) => {
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
    const { data: user } = await api.get("/api/v1/auth/me");
    set({ user, isAuthenticated: true });
  },
  logout: () => {
    localStorage.clear();
    set({ user: null, isAuthenticated: false });
  },
}));
