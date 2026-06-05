import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import toast from "react-hot-toast";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const login = useAuthStore((s) => s.login);
  const navigate = useNavigate();
  const API = import.meta.env.VITE_API_URL;

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch {
      toast.error("Invalid email or password");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-yellow-300 flex items-center justify-center p-4">
      <div className="neo-card w-full max-w-md">
        <h1 className="text-4xl font-black mb-2">Sign in to Playlistify</h1>
        <form onSubmit={handleSubmit} className="space-y-4">
          <input
            className="neo-input"
            type="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <input
            className="neo-input"
            type="password"
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <button
            type="submit"
            disabled={loading}
            className="neo-btn bg-black text-white w-full text-lg"
          >
            {loading ? "Signing in..." : "Sign In ->"}
          </button>
        </form>
        <div className="mt-6 space-y-3 border-t-4 border-black pt-4">
          <a
            href={`${API}/api/v1/auth/spotify`}
            className="neo-btn bg-green-400 w-full block text-center"
          >
            Continue with Spotify
          </a>
          <a
            href={`${API}/api/v1/auth/google`}
            className="neo-btn bg-red-400 w-full block text-center"
          >
            Continue with YouTube Music
          </a>
        </div>
      </div>
    </div>
  );
}