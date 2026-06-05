import csv
import io
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.playlist import Playlist, PlaylistTrack

router = APIRouter()


@router.get("/playlist/{playlist_id}/csv")
async def export_playlist_csv(
    playlist_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    playlist = (
        db.query(Playlist)
        .filter(Playlist.id == playlist_id, Playlist.user_id == current_user.id)
        .first()
    )
    if not playlist:
        raise HTTPException(404, "Playlist not found")

    tracks = (
        db.query(PlaylistTrack)
        .filter(PlaylistTrack.playlist_id == playlist.id)
        .order_by(PlaylistTrack.position)
        .all()
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["position", "title", "artist", "album", "duration_ms", "isrc"])
    for t in tracks:
        writer.writerow([t.position, t.title, t.artist, t.album, t.duration_ms, t.isrc])

    output.seek(0)
    filename = f"{playlist.name.replace(' ', '_')}.csv"
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
