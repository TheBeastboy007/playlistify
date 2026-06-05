import { useQuery } from "@tanstack/react-query";
import { Navigate } from "react-router-dom";
import api from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import AppLayout from "@/components/layout/AppLayout";
import NeoCard from "@/components/ui/NeoCard";

export default function Admin() {
  const user = useAuthStore((s) => s.user);

  const { data: stats } = useQuery({
    queryKey: ["admin-stats"],
    queryFn: () => api.get("/api/v1/admin/stats").then((r) => r.data),
    enabled: !!user?.is_admin,
  });

  const { data: users } = useQuery({
    queryKey: ["admin-users"],
    queryFn: () => api.get("/api/v1/admin/users").then((r) => r.data),
    enabled: !!user?.is_admin,
  });

  if (!user?.is_admin) return <Navigate to="/dashboard" replace />;

  return (
    <AppLayout>
      <div className="p-8">
        <h1 className="text-4xl font-black border-4 border-black bg-neo-pink inline-block px-4 py-2 shadow-neo mb-8">
          Admin Panel
        </h1>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {[
            { label: "Users", value: stats?.users },
            { label: "Active Users", value: stats?.active_users },
            { label: "Playlists", value: stats?.playlists },
            { label: "Conversions", value: stats?.conversions },
          ].map((s) => (
            <div key={s.label} className="neo-stat">
              <div className="text-3xl font-black">{s.value ?? "—"}</div>
              <div className="text-sm font-black uppercase">{s.label}</div>
            </div>
          ))}
        </div>

        <h2 className="text-xl font-black mb-4">Recent Users</h2>
        <div className="space-y-2">
          {users?.map((u: {
            id: string;
            email: string;
            username: string;
            plan: string;
            is_active: boolean;
          }) => (
            <NeoCard key={u.id} className="flex justify-between items-center py-3">
              <div>
                <span className="font-black">{u.username}</span>
                <span className="font-bold text-gray-600 ml-2">{u.email}</span>
              </div>
              <span className="neo-badge bg-neo-cyan">{u.plan}</span>
            </NeoCard>
          ))}
        </div>
      </div>
    </AppLayout>
  );
}
