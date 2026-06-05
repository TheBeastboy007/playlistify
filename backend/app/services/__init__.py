from app.services.spotify import SpotifyService
from app.services.youtube import YouTubeService
 
PLATFORM_SERVICES = {
    'spotify': SpotifyService,
    'youtube': YouTubeService,
}
 
def get_service(platform: str, user, db):
    from fastapi import HTTPException
    cls = PLATFORM_SERVICES.get(platform)
    if not cls: raise HTTPException(400, f'Platform not supported: {platform}')
    return cls(user=user, db=db)
