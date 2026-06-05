import httpx, base64
from datetime import datetime, timedelta
from typing import List
from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.user import User
 
BASE = 'https://api.spotify.com/v1'
TOKEN_URL = 'https://accounts.spotify.com/api/token'
 
class SpotifyService:
    def __init__(self, user: User, db: Session):
        self.user = user; self.db = db
        self._account = next((a for a in user.oauth_accounts if a.platform=='spotify'), None)
        if not self._account:
            from fastapi import HTTPException
            raise HTTPException(400, 'Spotify not connected')
 
    async def _ensure_token(self):
        if (self._account.expires_at and
                datetime.utcnow() >= self._account.expires_at - timedelta(minutes=5)):
            await self._refresh_token()
 
    async def _refresh_token(self):
        if not self._account.refresh_token: return
        b64 = base64.b64encode(f'{settings.SPOTIFY_CLIENT_ID}:{settings.SPOTIFY_CLIENT_SECRET}'.encode()).decode()
        async with httpx.AsyncClient() as c:
            r = await c.post(TOKEN_URL, data={'grant_type':'refresh_token',
                'refresh_token':self._account.refresh_token},
                headers={'Authorization':f'Basic {b64}'})
        data = r.json()
        self._account.access_token = data['access_token']
        if 'expires_in' in data:
            self._account.expires_at = datetime.utcnow() + timedelta(seconds=data['expires_in'])
        self.db.commit()
 
    def _headers(self): return {'Authorization': f'Bearer {self._account.access_token}'}
 
    async def get_user_playlists(self) -> list:
        await self._ensure_token()
        results, url = [], f'{BASE}/me/playlists?limit=50'
        async with httpx.AsyncClient() as c:
            while url:
                r = await c.get(url, headers=self._headers()); r.raise_for_status()
                data = r.json(); results.extend(data.get('items',[])); url = data.get('next')
        return results
 
    async def get_tracks(self, playlist_id: str) -> list:
        await self._ensure_token()
        tracks, url = [], f'{BASE}/playlists/{playlist_id}/tracks?limit=100'
        async with httpx.AsyncClient() as c:
            while url:
                r = await c.get(url, headers=self._headers()); r.raise_for_status()
                data = r.json()
                for item in data.get('items',[]):
                    if item.get('track'): tracks.append(self._parse_track(item['track']))
                url = data.get('next')
        return tracks
 
    def _parse_track(self, t):
        return {'title':t['name'], 'artist':t['artists'][0]['name'] if t.get('artists') else '',
                'album':t.get('album',{}).get('name'), 'duration_ms':t.get('duration_ms'),
                'isrc':t.get('external_ids',{}).get('isrc'), 'popularity':t.get('popularity',0),
                'platform_id':t['id']}
 
    async def search(self, title: str, artist: str) -> list:
        await self._ensure_token()
        async with httpx.AsyncClient() as c:
            r = await c.get(f'{BASE}/search',
                params={'q':f'track:{title} artist:{artist}','type':'track','limit':5},
                headers=self._headers()); r.raise_for_status()
        return [self._parse_track(t) for t in r.json().get('tracks',{}).get('items',[])]
 
    async def create_playlist(self, name: str, track_ids: List[str]) -> str:
        await self._ensure_token()
        async with httpx.AsyncClient() as c:
            me = await c.get(f'{BASE}/me', headers=self._headers())
        user_id = me.json()['id']
        async with httpx.AsyncClient() as c:
            pl = await c.post(f'{BASE}/users/{user_id}/playlists',
                headers=self._headers(), json={'name':name,'public':True})
        playlist_id = pl.json()['id']
        for i in range(0, len(track_ids), 100):
            uris = [f'spotify:track:{tid}' for tid in track_ids[i:i+100]]
            async with httpx.AsyncClient() as c:
                await c.post(f'{BASE}/playlists/{playlist_id}/tracks',
                    headers=self._headers(), json={'uris':uris})
        return playlist_id
