from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversion import Conversion
from app.models.playlist import Playlist

router = APIRouter()


@router.get("/")
async def get_analytics(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    conversions = (
        db.query(Conversion)
        .filter(Conversion.user_id == current_user.id)
        .all()
    )
    completed = [c for c in conversions if c.status == "completed"]
    total_tracks = sum(c.matched_tracks or 0 for c in completed)
    rates = [float(c.match_rate) for c in completed if c.match_rate is not None]
    avg_match_rate = round(sum(rates) / len(rates), 1) if rates else 0
    playlist_count = (
        db.query(func.count(Playlist.id))
        .filter(Playlist.user_id == current_user.id)
        .scalar()
    )
    return {
        "total_conversions": len(conversions),
        "completed_conversions": len(completed),
        "total_tracks": total_tracks,
        "avg_match_rate": avg_match_rate,
        "playlist_count": playlist_count,
    }
