from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.conversion import Conversion
from app.models.playlist import Playlist
from app.workers.conversion_worker import run_conversion
 
router = APIRouter()
 
@router.post('/', status_code=202)
async def start_conversion(data: dict, current_user=Depends(get_current_user),
                            db: Session=Depends(get_db)):
    pl = db.query(Playlist).filter_by(id=data['playlist_id'],user_id=current_user.id).first()
    if not pl: raise HTTPException(404, 'Source playlist not found')
    conv = Conversion(user_id=current_user.id, source_platform=data['source_platform'],
        target_platform=data['target_platform'], source_playlist_id=pl.id, status='pending')
    db.add(conv); db.commit(); db.refresh(conv)
    run_conversion.delay(str(conv.id))
    return {'conversion_id': str(conv.id), 'status': 'pending'}
 
@router.get('/')
async def list_conversions(limit:int=20, offset:int=0,
    current_user=Depends(get_current_user), db: Session=Depends(get_db)):
    return (db.query(Conversion).filter(Conversion.user_id==current_user.id)
            .order_by(Conversion.started_at.desc()).limit(limit).offset(offset).all())
 
@router.get('/{conv_id}')
async def get_conversion(conv_id: str, current_user=Depends(get_current_user),
                          db: Session=Depends(get_db)):
    conv = db.query(Conversion).filter_by(id=conv_id, user_id=current_user.id).first()
    if not conv: raise HTTPException(404, 'Not found')
    return conv
