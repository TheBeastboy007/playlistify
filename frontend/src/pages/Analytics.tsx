import { useQuery } from "@tanstack/react-query";
import api from "@/services/api";
import AppLayout from "@/components/layout/AppLayout";
import NeoCard from "@/components/ui/NeoCard";

export default function Analytics() {
  const { data: stats, isLoading } = useQuery({
    queryKey: ["analytics"],
    queryFn: () => api.get("/api/v1/analytics").then((r) => r.data),
  });

  const cards = [
    { label: "Total Conversions", value: stats?.total_conversions, color: "yellow" },
    { label: "Completed", value: stats?.completed_conversions, color: "green" },
    { label: "Tracks Moved", value: stats?.total_tracks, color: "cyan" },
    { label: "Avg Match Rate", value: stats ? `${stats.avg_match_rate}%` : "—", color: "pink" },
    { label: "Playlists Saved", value: stats?.playlist_count, color: "white" },
  ] as const;

  return (
    <AppLayout>
      <div className="p-8">
        <h1 className="text-4xl font-black border-4 border-black bg-white inline-block px-4 py-2 shadow-neo mb-8">
          Analytics
        </h1>

        {isLoading ? (
          <p className="font-bold">Loading...</p>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {cards.map((card) => (
              <NeoCard key={card.label} accent={card.color}>
                <div className="text-4xl font-black">{card.value ?? "—"}</div>
                <div className="text-sm font-black uppercase mt-2">{card.label}</div>
              </NeoCard>
            ))}
          </div>
        )}
      </div>
    </AppLayout>
  );
}
