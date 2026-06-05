import { useQuery } from "@tanstack/react-query";
import api from "@/services/api";
import AppLayout from "@/components/layout/AppLayout";
import NeoCard from "@/components/ui/NeoCard";
import StatusBadge from "@/components/StatusBadge";

export default function History() {
  const { data: conversions, isLoading } = useQuery({
    queryKey: ["conversions", "all"],
    queryFn: () => api.get("/api/v1/conversions?limit=50").then((r) => r.data),
  });

  return (
    <AppLayout>
      <div className="p-8">
        <h1 className="text-4xl font-black border-4 border-black bg-white inline-block px-4 py-2 shadow-neo mb-8">
          Conversion History
        </h1>

        {isLoading && <p className="font-bold">Loading...</p>}

        <div className="space-y-3">
          {conversions?.map((c: {
            id: string;
            source_platform: string;
            target_platform: string;
            matched_tracks: number;
            total_tracks: number;
            status: string;
            match_rate: number | null;
            started_at: string;
          }) => (
            <NeoCard key={c.id} className="flex flex-wrap items-center justify-between gap-4">
              <div>
                <p className="font-black text-lg">
                  {c.source_platform} → {c.target_platform}
                </p>
                <p className="text-sm font-bold text-gray-600">
                  {new Date(c.started_at).toLocaleString()}
                </p>
              </div>
              <div className="flex items-center gap-4">
                <span className="font-bold">
                  {c.matched_tracks}/{c.total_tracks} matched
                  {c.match_rate != null && ` (${c.match_rate}%)`}
                </span>
                <StatusBadge status={c.status} />
              </div>
            </NeoCard>
          ))}
          {!isLoading && conversions?.length === 0 && (
            <NeoCard accent="cyan">
              <p className="font-black">No conversions yet.</p>
              <p className="font-bold mt-1">Head to Convert to move your first playlist.</p>
            </NeoCard>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
