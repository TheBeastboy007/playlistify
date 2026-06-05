import httpx
from typing import List
from sqlalchemy.orm import Session
from app.models.user import User
 
YT_BASE = 'https://www.googleapis.com/youtube/v3'
 
class YouTubeService:
    def __init__(self, user: User, db: Session):
        self.user = user; self.db = db
        self._account = next((a for a in user.oauth_accounts if a.platform=='youtube'), None)
        if not self._account:
            from fastapi import HTTPException
            raise HTTPException(400, 'YouTube not connected')
 
    def _headers(self): return {'Authorization': f'Bearer {self._account.access_token}'}
 
    async def get_user_playlists(self) -> list:
        playlists, page_token = [], None
        async with httpx.AsyncClient() as c:
            while True:
                params = {'part':'snippet,contentDetails','mine':'true','maxResults':'50'}
                if page_token: params['pageToken'] = page_token
                r = await c.get(f'{YT_BASE}/playlists', params=params, headers=self._headers())
                r.raise_for_status(); data = r.json()
                playlists.extend(data.get('items',[]))
                page_token = data.get('nextPageToken')
                if not page_token: break
        return playlists
 
    async def get_tracks(self, playlist_id: str) -> list:
        tracks, page_token = [], None
        async with httpx.AsyncClient() as c:
            while True:
                params = {'part':'snippet','playlistId':playlist_id,'maxResults':'50'}
                if page_token: params['pageToken'] = page_token
                r = await c.get(f'{YT_BASE}/playlistItems', params=params, headers=self._headers())
                r.raise_for_status(); data = r.json()
                for item in data.get('items',[]):
                    sn = item.get('snippet',{}); title = sn.get('title','')
                    artist, song = title.split(' - ',1) if ' - ' in title else ('', title)
                    tracks.append({'title':song.strip(),'artist':artist.strip(),
                        'album':None,'duration_ms':None,'isrc':None,
                        'platform_id':sn.get('resourceId',{}).get('videoId')})
                page_token = data.get('nextPageToken')
                if not page_token: break
        return tracks
 
    async def search(self, title: str, artist: str) -> list:
        async with httpx.AsyncClient() as c:
            r = await c.get(f'{YT_BASE}/search',
                params={'part':'snippet','q':f'{artist} {title} official',
                        'type':'video','maxResults':'5','videoCategoryId':'10'},
                headers=self._headers())
        return [{'platform_id':i['id']['videoId'],'title':i['snippet']['title'],
                 'artist':i['snippet']['channelTitle'],'duration_ms':None}
                for i in r.json().get('items',[])]
 
    async def create_playlist(self, name: str, track_ids: List[str]) -> str:
        async with httpx.AsyncClient() as c:
            r = await c.post(f'{YT_BASE}/playlists', params={'part':'snippet,status'},
                headers=self._headers(),
                json={'snippet':{'title':name},'status':{'privacyStatus':'public'}})
        playlist_id = r.json()['id']
        for vid_id in track_ids:
            async with httpx.AsyncClient() as c:
                await c.post(f'{YT_BASE}/playlistItems', params={'part':'snippet'},
                    headers=self._headers(),
                    json={'snippet':{'playlistId':playlist_id,
                        'resourceId':{'kind':'youtube#video','videoId':vid_id}}})
        return playlist_id
