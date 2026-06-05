import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import NeoButton from "@/components/ui/NeoButton";
import NeoCard from "@/components/ui/NeoCard";
import NeoInput from "@/components/ui/NeoInput";
import toast from "react-hot-toast";

export default function Register() {
  const [form, setForm] = useState({
    email: "",
    username: "",
    full_name: "",
    password: "",
  });
  const [loading, setLoading] = useState(false);
  const register = useAuthStore((s) => s.register);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await register(form);
      navigate("/dashboard");
      toast.success("Account created!");
    } catch {
      toast.error("Registration failed. Email or username may be taken.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-neo-cyan flex items-center justify-center p-4">
      <NeoCard className="w-full max-w-md">
        <h1 className="text-4xl font-black mb-2">Create Account</h1>
        <p className="font-bold mb-6">Join the universal playlist hub</p>

        <form onSubmit={handleSubmit} className="space-y-4">
          <NeoInput
            label="Email"
            type="email"
            value={form.email}
            onChange={(e) => setForm({ ...form, email: e.target.value })}
            required
          />
          <NeoInput
            label="Username"
            value={form.username}
            onChange={(e) => setForm({ ...form, username: e.target.value })}
            required
          />
          <NeoInput
            label="Full Name"
            value={form.full_name}
            onChange={(e) => setForm({ ...form, full_name: e.target.value })}
          />
          <NeoInput
            label="Password"
            type="password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            required
            minLength={8}
          />
          <NeoButton type="submit" fullWidth disabled={loading}>
            {loading ? "Creating..." : "Create Account →"}
          </NeoButton>
        </form>

        <p className="mt-6 font-bold text-center">
          Already have an account?{" "}
          <Link to="/login" className="underline hover:bg-neo-yellow px-1">
            Sign in
          </Link>
        </p>
      </NeoCard>
    </div>
  );
}
