import httpx
from app.models.playlist import Playlist
from app.models.track import Track
from app.core.config import settings

class SpotifyService:
    BASE = 'https://api.spotify.com/v1'

    def __init__(self, user, db):
        self.user = user
        self.db = db
        account = next(a for a in user.oauth_accounts
                       if a.platform == 'spotify')
        self.token = account.access_token

    def _headers(self):
        return {'Authorization': f'Bearer {self.token}'}

    async def get_user_playlists(self) -> list:
        async with httpx.AsyncClient() as client:
            r = await client.get(
                f'{self.BASE}/me/playlists?limit=50',
                headers=self._headers()
            )
        r.raise_for_status()
        return r.json()['items']

    async def get_tracks(self, playlist_id: str) -> list:
        tracks = []
        url = f'{self.BASE}/playlists/{playlist_id}/tracks'
        async with httpx.AsyncClient() as client:
            while url:
                r = await client.get(url, headers=self._headers())
                r.raise_for_status()
                data = r.json()
                tracks.extend(data['items'])
                url = data.get('next')
        return [self._parse_track(i['track']) for i in tracks if i.get('track')]

    def _parse_track(self, t: dict) -> Track:
        return Track(
            title=t['name'],
            artist=t['artists'][0]['name'],
            album=t['album']['name'],
            duration_ms=t['duration_ms'],
            isrc=t.get('external_ids', {}).get('isrc'),
            popularity=t.get('popularity', 0),
        )

    async def search(self, title: str, artist: str) -> list:
        q = f'track:{title} artist:{artist}'
        async with httpx.AsyncClient() as client:
            r = await client.get(
                f'{self.BASE}/search?q={q}&type=track&limit=5',
                headers=self._headers()
            )
        return [self._candidate(t) for t in r.json()['tracks']['items']]

    async def create_playlist(self, name: str, track_ids: list) -> str:
        async with httpx.AsyncClient() as client:
            # 1) Create
            r = await client.post(
                f'{self.BASE}/me/playlists',
                headers=self._headers(),
                json={'name': name, 'public': True}
            )
            playlist_id = r.json()['id']
            # 2) Add tracks in batches of 100
            for i in range(0, len(track_ids), 100):
                batch = [f'spotify:track:{t}' for t in track_ids[i:i+100]]
                await client.post(
                    f'{self.BASE}/playlists/{playlist_id}/tracks',
                    headers=self._headers(),
                    json={'uris': batch}
                )
        return playlist_id