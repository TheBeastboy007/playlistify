from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.playlist import Playlist, PlaylistTrack
from app.schemas.playlist import PlaylistOut, ImportRequest
from app.services import get_service
 
router = APIRouter()
 
@router.get('/', response_model=List[PlaylistOut])
async def list_playlists(platform: Optional[str]=None,
    current_user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    q = db.query(Playlist).filter(Playlist.user_id==current_user.id)
    if platform: q = q.filter(Playlist.platform==platform)
    return q.order_by(Playlist.updated_at.desc()).all()
 
@router.get('/remote')
async def list_remote_playlists(platform: str,
    current_user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    svc = get_service(platform, current_user, db)
    raw = await svc.get_user_playlists(); results = []
    for item in raw:
        if platform == 'spotify':
            results.append({'platform_id':item['id'],'name':item['name'],
                'image_url':(item.get('images') or [{}])[0].get('url'),
                'track_count':item.get('tracks',{}).get('total',0)})
        elif platform == 'youtube':
            results.append({'platform_id':item['id'],'name':item['snippet']['title'],
                'image_url':item['snippet'].get('thumbnails',{}).get('default',{}).get('url'),
                'track_count':item.get('contentDetails',{}).get('itemCount',0)})
    return results
 
@router.post('/import', status_code=201)
async def import_playlist(data: ImportRequest,
    current_user: User=Depends(get_current_user), db: Session=Depends(get_db)):
    existing = db.query(Playlist).filter_by(user_id=current_user.id,
        platform=data.platform, platform_id=data.playlist_id).first()
    if existing: return {'status':'already_imported','playlist_id':str(existing.id)}
    svc=get_service(data.platform,current_user,db); tracks=await svc.get_tracks(data.playlist_id)
    all_pl=await svc.get_user_playlists()
    meta=next((p for p in all_pl if p.get('id')==data.playlist_id),{})
    pl=Playlist(user_id=current_user.id, platform=data.platform, platform_id=data.playlist_id,
        name=(meta.get('name') or meta.get('snippet',{}).get('title') or 'Untitled'),
        track_count=len(tracks))
    db.add(pl); db.flush()
    for pos,t in enumerate(tracks):
        db.add(PlaylistTrack(playlist_id=pl.id, position=pos, title=t['title'],
            artist=t['artist'], album=t.get('album'), duration_ms=t.get('duration_ms'),
            isrc=t.get('isrc'), platform_id=t.get('platform_id'), popularity=t.get('popularity',0)))
    db.commit(); db.refresh(pl)
    return {'status':'imported','playlist_id':str(pl.id)}
