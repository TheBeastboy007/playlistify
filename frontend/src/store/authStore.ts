import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import api from '@/services/api';

interface User {
  id: string; email: string; username: string;
  full_name: string; avatar_url: string | null; plan: string;
}

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  refreshToken: () => Promise<boolean>;
}

export const useAuthStore = create<AuthState>()(persist(
  (set, get) => ({
    user: null,
    accessToken: null,
    refreshToken: null,
    isAuthenticated: false,

    login: async (email, password) => {
      const { data } = await api.post('/api/v1/auth/login', {
        username: email, password,
      }, { headers: { 'Content-Type': 'application/x-www-form-urlencoded' } });
      const { data: user } = await api.get('/api/v1/auth/me', {
        headers: { Authorization: `Bearer ${data.access_token}` },
      });
      set({ accessToken: data.access_token,
            refreshToken: data.refresh_token,
            user, isAuthenticated: true });
    },

    logout: () => set({ user: null, accessToken: null,
                         refreshToken: null, isAuthenticated: false }),

    refreshToken: async () => {
      try {
        const token = get().refreshToken;
        if (!token) return false;
        const { data } = await api.post('/api/v1/auth/refresh', { token });
        set({ accessToken: data.access_token });
        return true;
      } catch { return false; }
    },
  }),
  { name: 'auth-storage' }
));