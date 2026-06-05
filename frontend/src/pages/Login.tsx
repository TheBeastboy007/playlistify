import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import NeoButton from "@/components/ui/NeoButton";
import NeoCard from "@/components/ui/NeoCard";
import NeoInput from "@/components/ui/NeoInput";
import toast from "react-hot-toast";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const login = useAuthStore((s) => s.login);
  const navigate = useNavigate();
  const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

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
    <div className="min-h-screen bg-neo-yellow flex items-center justify-center p-4">
      <NeoCard className="w-full max-w-md">
        <h1 className="text-4xl font-black mb-1">Playlistify</h1>
        <p className="font-bold mb-6 text-sm uppercase">Universal Playlist Hub</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <NeoInput
            label="Email"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
          <NeoInput
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
          <NeoButton type="submit" fullWidth disabled={loading}>
            {loading ? "Signing in..." : "Sign In →"}
          </NeoButton>
        </form>

        <p className="mt-4 font-bold text-center text-sm">
          No account?{" "}
          <Link to="/register" className="underline hover:bg-neo-cyan px-1">
            Register
          </Link>
        </p>

        <div className="mt-6 space-y-3 border-t-4 border-black pt-4">
          <a
            href={`${API}/api/v1/auth/spotify`}
            className="neo-btn bg-neo-green w-full block text-center"
          >
            Continue with Spotify
          </a>
          <a
            href={`${API}/api/v1/auth/google`}
            className="neo-btn bg-neo-red w-full block text-center"
          >
            Continue with YouTube Music
          </a>
        </div>
      </NeoCard>
    </div>
  );
}
