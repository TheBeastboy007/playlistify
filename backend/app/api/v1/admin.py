from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_admin_user
from app.models.user import User
from app.models.conversion import Conversion
from app.models.playlist import Playlist

router = APIRouter()


@router.get("/stats")
async def admin_stats(
    _: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
):
    return {
        "users": db.query(func.count(User.id)).scalar(),
        "playlists": db.query(func.count(Playlist.id)).scalar(),
        "conversions": db.query(func.count(Conversion.id)).scalar(),
        "active_users": db.query(func.count(User.id)).filter(User.is_active.is_(True)).scalar(),
    }


@router.get("/users")
async def list_users(
    _: User = Depends(get_admin_user),
    db: Session = Depends(get_db),
    limit: int = 50,
    offset: int = 0,
):
    users = db.query(User).order_by(User.created_at.desc()).limit(limit).offset(offset).all()
    return [
        {
            "id": str(u.id),
            "email": u.email,
            "username": u.username,
            "plan": u.plan,
            "is_active": u.is_active,
            "is_admin": u.is_admin,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]
