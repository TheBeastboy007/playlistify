import { useQuery } from "@tanstack/react-query";
import api from "@/services/api";
import { useAuthStore } from "@/store/authStore";

export default function Dashboard() {
  const user = useAuthStore((s) => s.user);

  const { data: stats } = useQuery({
    queryKey: ["analytics"],
    queryFn: () => api.get("/api/v1/analytics").then((r) => r.data),
  });

  const { data: conversions } = useQuery({
    queryKey: ["conversions"],
    queryFn: () => api.get("/api/v1/conversions?limit=5").then((r) => r.data),
  });

  return (
    <div className="p-8 bg-white min-h-screen">
      <h1 className="text-3xl font-black mb-6">
        Welcome back, {user?.full_name} 👋
      </h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        {[
          { label: "Total Conversions", value: stats?.total_conversions },
          { label: "Tracks Moved", value: stats?.total_tracks },
          { label: "Match Rate", value: `${stats?.avg_match_rate}%` },
          { label: "Playlists", value: stats?.playlist_count },
        ].map((stat) => (
          <div
            key={stat.label}
            className="border-4 border-black p-4 shadow-[4px_4px_0_black]
                          bg-yellow-300"
          >
            <div className="text-3xl font-black">{stat.value ?? "—"}</div>
            <div className="text-sm font-bold mt-1">{stat.label}</div>
          </div>
        ))}
      </div>

      {/* Recent Conversions */}
      <h2 className="text-xl font-black mb-4">Recent Conversions</h2>
      {conversions?.map((c: any) => (
        <div
          key={c.id}
          className="flex justify-between items-center border-2
                        border-black p-3 mb-2 hover:bg-gray-50"
        >
          <span className="font-bold">
            {c.source_platform} → {c.target_platform}
          </span>
          <span>
            {c.matched_tracks}/{c.total_tracks} matched
          </span>
          <StatusBadge status={c.status} />
        </div>
      ))}
    </div>
  );
