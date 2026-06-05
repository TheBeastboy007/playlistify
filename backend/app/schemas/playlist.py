from pydantic import BaseModel
from typing import Optional, List
import uuid
 
class TrackOut(BaseModel):
    id: uuid.UUID; position: int; title: str; artist: str
    album: Optional[str]; duration_ms: Optional[int]
    isrc: Optional[str]; platform_id: Optional[str]
    class Config: from_attributes = True
 
class PlaylistOut(BaseModel):
    id: uuid.UUID; platform: str; platform_id: str; name: str
    description: Optional[str]; image_url: Optional[str]; track_count: int
    tracks: Optional[List[TrackOut]] = None
    class Config: from_attributes = True
 
class ImportRequest(BaseModel):
    platform: str; playlist_id: str
