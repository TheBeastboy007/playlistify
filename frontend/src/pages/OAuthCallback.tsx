import { useEffect } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useAuthStore } from "@/store/authStore";
import toast from "react-hot-toast";

export default function OAuthCallback() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const completeOAuth = useAuthStore((s) => s.completeOAuth);

  useEffect(() => {
    const access = params.get("access_token");
    const refresh = params.get("refresh_token");
    if (!access || !refresh) {
      toast.error("OAuth failed");
      navigate("/login");
      return;
    }
    completeOAuth(access, refresh)
      .then(() => {
        toast.success("Connected!");
        navigate("/dashboard");
      })
      .catch(() => {
        toast.error("OAuth failed");
        navigate("/login");
      });
  }, [params, navigate, completeOAuth]);

  return (
    <div className="min-h-screen bg-neo-yellow flex items-center justify-center">
      <div className="neo-card text-center">
        <h1 className="text-2xl font-black">Connecting your account...</h1>
        <p className="font-bold mt-2">Please wait</p>
      </div>
    </div>
  );
}
