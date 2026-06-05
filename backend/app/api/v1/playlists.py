from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.user import User
from app.models.playlist import Playlist
from app.services.spotify import SpotifyService
from app.schemas.playlist import PlaylistResponse, ImportRequest
from app.api.deps import get_current_user
from typing import List

router = APIRouter()

@router.get('/', response_model=List[PlaylistResponse])
async def list_playlists(
    platform: str = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Playlist).filter(Playlist.user_id == current_user.id)
    if platform:
        query = query.filter(Playlist.platform == platform)
    return query.all()

@router.post('/import')
async def import_playlist(
    data: ImportRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    service = get_platform_service(data.platform, current_user, db)
    playlist = await service.fetch_playlist(data.playlist_id)
    db.add(playlist)
    db.commit()
    return {'status': 'imported', 'playlist_id': str(playlist.id)}

def get_platform_service(platform: str, user, db):
    services = {
        'spotify': SpotifyService,
        'youtube': YouTubeMusicService,
        'apple': AppleMusicService,
        'amazon': AmazonMusicService,
        'deezer': DeezerService,
        'tidal': TidalService,
        'soundcloud': SoundCloudService,
    }
    cls = services.get(platform)
    if not cls:
        raise HTTPException(400, f'Unknown platform: {platform}')
    return cls(user=user, db=db)