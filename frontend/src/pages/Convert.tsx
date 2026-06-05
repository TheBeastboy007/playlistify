import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import api from "@/services/api";
import AppLayout from "@/components/layout/AppLayout";
import PlatformSelector from "@/components/PlatformSelector";
import NeoButton from "@/components/ui/NeoButton";
import NeoCard from "@/components/ui/NeoCard";
import { pollConversionStatus } from "@/utils/pollConversion";
import toast from "react-hot-toast";

type RemotePlaylist = {
  platform_id: string;
  name: string;
  track_count: number;
  image_url?: string;
};

type LocalPlaylist = {
  id: string;
  name: string;
  track_count: number;
};

export default function Convert() {
  const [source, setSource] = useState("spotify");
  const [target, setTarget] = useState("youtube");
  const [selectedPlaylist, setSelectedPlaylist] = useState<string | null>(null);
  const [tab, setTab] = useState<"import" | "convert">("import");
  const qc = useQueryClient();

  const { data: remotePlaylists, isLoading: remoteLoading, refetch: refetchRemote } = useQuery({
    queryKey: ["remote-playlists", source],
    queryFn: () => api.get(`/api/v1/playlists/remote?platform=${source}`).then((r) => r.data),
    enabled: tab === "import",
    retry: false,
  });

  const { data: localPlaylists } = useQuery({
    queryKey: ["playlists", source],
    queryFn: () => api.get(`/api/v1/playlists?platform=${source}`).then((r) => r.data),
    enabled: tab === "convert",
  });

  const importMutation = useMutation({
    mutationFn: (playlistId: string) =>
      api.post("/api/v1/playlists/import", {
        platform: source,
        playlist_id: playlistId,
      }),
    onSuccess: () => {
      toast.success("Playlist imported!");
      qc.invalidateQueries({ queryKey: ["playlists"] });
      setTab("convert");
    },
    onError: () => toast.error("Import failed. Connect your account first."),
  });

  const convertMutation = useMutation({
    mutationFn: (payload: object) =>
      api.post("/api/v1/conversions", payload).then((r) => r.data),
    onSuccess: (data) => {
      pollConversionStatus(data.conversion_id);
      qc.invalidateQueries({ queryKey: ["conversions"] });
    },
    onError: () => toast.error("Conversion failed to start"),
  });

  const handleConvert = () => {
    if (!selectedPlaylist) return;
    convertMutation.mutate({
      source_platform: source,
      target_platform: target,
      playlist_id: selectedPlaylist,
    });
  };

  return (
    <AppLayout>
      <div className="p-8 max-w-4xl">
        <h1 className="text-4xl font-black border-4 border-black bg-white inline-block px-4 py-2 shadow-neo-lg mb-8">
          Convert Playlist
        </h1>

        <div className="grid grid-cols-2 gap-4 mb-6">
          <PlatformSelector label="From" value={source} onChange={setSource} />
          <PlatformSelector label="To" value={target} onChange={setTarget} />
        </div>

        <div className="flex gap-3 mb-6">
          <NeoButton
            variant={tab === "import" ? "primary" : "secondary"}
            onClick={() => setTab("import")}
          >
            1. Import
          </NeoButton>
          <NeoButton
            variant={tab === "convert" ? "primary" : "secondary"}
            onClick={() => setTab("convert")}
          >
            2. Convert
          </NeoButton>
        </div>

        {tab === "import" && (
          <NeoCard className="mb-6">
            <div className="flex justify-between items-center mb-4">
              <h2 className="font-black text-lg">Import from {source}</h2>
              <NeoButton variant="secondary" onClick={() => refetchRemote()}>
                Refresh
              </NeoButton>
            </div>
            {remoteLoading && <p className="font-bold">Loading remote playlists...</p>}
            {remotePlaylists?.map((pl: RemotePlaylist) => (
              <div
                key={pl.platform_id}
                className="flex justify-between items-center border-4 border-black p-3 mb-2 bg-neo-yellow"
              >
                <span className="font-black">
                  {pl.name} — {pl.track_count} tracks
                </span>
                <NeoButton
                  variant="accent"
                  onClick={() => importMutation.mutate(pl.platform_id)}
                  disabled={importMutation.isPending}
                >
                  Import
                </NeoButton>
              </div>
            ))}
            {!remoteLoading && remotePlaylists?.length === 0 && (
              <p className="font-bold">
                No playlists found. Connect {source} via login page first.
              </p>
            )}
          </NeoCard>
        )}

        {tab === "convert" && (
          <>
            <NeoCard className="mb-6">
              <h2 className="font-black text-lg mb-4">Select imported playlist</h2>
              {localPlaylists?.map((pl: LocalPlaylist) => (
                <div
                  key={pl.id}
                  onClick={() => setSelectedPlaylist(pl.id)}
                  className={`p-3 cursor-pointer border-4 mb-2 font-bold transition-all ${
                    selectedPlaylist === pl.id
                      ? "border-black bg-neo-green shadow-neo"
                      : "border-transparent hover:border-black bg-white"
                  }`}
                >
                  {pl.name} — {pl.track_count} tracks
                </div>
              ))}
              {!localPlaylists?.length && (
                <p className="font-bold">Import a playlist first (step 1).</p>
              )}
            </NeoCard>

            <NeoButton
              fullWidth
              onClick={handleConvert}
              disabled={!selectedPlaylist || convertMutation.isPending || source === target}
            >
              {convertMutation.isPending ? "Starting..." : "Convert Now →"}
            </NeoButton>
            {source === target && (
              <p className="font-bold text-neo-red mt-2">Source and target must differ.</p>
            )}
          </>
        )}
      </div>
    </AppLayout>
  );
}
