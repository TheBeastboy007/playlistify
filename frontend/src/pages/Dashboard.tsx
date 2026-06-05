import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import api from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import AppLayout from "@/components/layout/AppLayout";
import NeoCard from "@/components/ui/NeoCard";
import NeoButton from "@/components/ui/NeoButton";
import StatusBadge from "@/components/StatusBadge";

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
    <AppLayout>
      <div className="p-8">
        <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
          <h1 className="text-3xl font-black">
            Welcome back, {user?.full_name || user?.username}
          </h1>
          <Link to="/convert">
            <NeoButton variant="accent">Convert Playlist →</NeoButton>
          </Link>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
          {[
            { label: "Total Conversions", value: stats?.total_conversions },
            { label: "Tracks Moved", value: stats?.total_tracks },
            { label: "Match Rate", value: stats ? `${stats.avg_match_rate}%` : "—" },
            { label: "Playlists", value: stats?.playlist_count },
          ].map((stat) => (
            <div key={stat.label} className="neo-stat">
              <div className="text-3xl font-black">{stat.value ?? "—"}</div>
              <div className="text-sm font-black uppercase mt-1">{stat.label}</div>
            </div>
          ))}
        </div>

        <h2 className="text-xl font-black mb-4">Recent Conversions</h2>
        <NeoCard>
          {conversions?.length ? (
            conversions.map((c: {
              id: string;
              source_platform: string;
              target_platform: string;
              matched_tracks: number;
              total_tracks: number;
              status: string;
            }) => (
              <div
                key={c.id}
                className="flex flex-wrap justify-between items-center border-b-4 border-black last:border-b-0 py-3 gap-2"
              >
                <span className="font-black">
                  {c.source_platform} → {c.target_platform}
                </span>
                <span className="font-bold">
                  {c.matched_tracks}/{c.total_tracks} matched
                </span>
                <StatusBadge status={c.status} />
              </div>
            ))
          ) : (
            <p className="font-bold">No conversions yet. Start your first transfer!</p>
          )}
        </NeoCard>
      </div>
    </AppLayout>
  );
}
