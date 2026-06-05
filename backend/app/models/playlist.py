import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, Integer, DateTime, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base
 
class Playlist(Base):
    __tablename__ = 'playlists'
    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id     = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'))
    platform    = Column(String(50), nullable=False)
    platform_id = Column(String(255), nullable=False)
    name        = Column(String(500), nullable=False)
    description = Column(Text)
    image_url   = Column(Text)
    is_public   = Column(Boolean, default=True)
    track_count = Column(Integer, default=0)
    raw_metadata= Column(JSONB)
    created_at  = Column(DateTime, default=datetime.utcnow)
    updated_at  = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user   = relationship('User', back_populates='playlists')
    tracks = relationship('PlaylistTrack', back_populates='playlist',
                          cascade='all, delete-orphan', order_by='PlaylistTrack.position')
 
class PlaylistTrack(Base):
    __tablename__ = 'playlist_tracks'
    id          = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    playlist_id = Column(UUID(as_uuid=True), ForeignKey('playlists.id', ondelete='CASCADE'))
    position    = Column(Integer, nullable=False)
    title       = Column(String(500), nullable=False)
    artist      = Column(String(500), nullable=False)
    album       = Column(String(500))
    duration_ms = Column(Integer)
    isrc        = Column(String(20))
    platform_id = Column(String(255))
    popularity  = Column(Integer, default=0)
    added_at    = Column(DateTime, default=datetime.utcnow)
    playlist = relationship('Playlist', back_populates='tracks')