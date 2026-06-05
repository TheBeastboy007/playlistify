import { useState } from 'react';
import { useQuery, useMutation } from '@tanstack/react-query';
import api from '@/services/api';

const PLATFORMS = ['spotify','youtube','apple','amazon','deezer','tidal','soundcloud'];

export default function ConvertPage() {
  const [source, setSource] = useState('spotify');
  const [target, setTarget] = useState('youtube');
  const [selectedPlaylist, setSelectedPlaylist] = useState<string | null>(null);

  const { data: playlists } = useQuery({
    queryKey: ['playlists', source],
    queryFn: () => api.get(`/api/v1/playlists?platform=${source}`).then(r => r.data),
  });

  const convertMutation = useMutation({
    mutationFn: (payload: object) =>
      api.post('/api/v1/conversions', payload).then(r => r.data),
    onSuccess: (data) => {
      // Poll for status
      pollConversionStatus(data.conversion_id);
    },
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
    <div className='min-h-screen bg-yellow-300 p-8'>
      <div className='max-w-3xl mx-auto'>
        <h1 className='text-4xl font-black border-4 border-black
                       bg-white p-4 shadow-[6px_6px_0_black] mb-8'>
          Convert Playlist
        </h1>

        {/* Platform Selectors */}
        <div className='grid grid-cols-2 gap-4 mb-6'>
          <PlatformSelector label='From' value={source} onChange={setSource} />
          <PlatformSelector label='To'   value={target} onChange={setTarget} />
        </div>

        {/* Playlist Picker */}
        <div className='bg-white border-4 border-black shadow-[4px_4px_0_black] p-4 mb-6'>
          {playlists?.map((pl: any) => (
            <div key={pl.id}
              onClick={() => setSelectedPlaylist(pl.id)}
              className={`p-3 cursor-pointer border-2 mb-2
                ${selectedPlaylist === pl.id
                  ? 'border-black bg-green-400 font-bold'
                  : 'border-transparent hover:border-black'}`}>
              {pl.name} — {pl.track_count} tracks
            </div>
          ))}
        </div>

        <button
          onClick={handleConvert}
          disabled={!selectedPlaylist || convertMutation.isPending}
          className='w-full bg-black text-white font-black text-xl py-4
                     border-4 border-black hover:bg-yellow-400
                     hover:text-black transition-all active:translate-y-1'>
          {convertMutation.isPending ? 'Converting...' : 'Convert Now →'}
        </button>
      </div>
    </div>
  );
}