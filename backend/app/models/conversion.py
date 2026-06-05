import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Numeric, ForeignKey
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from app.db.base import Base
 
class Conversion(Base):
    __tablename__ = 'conversions'
    id                 = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id            = Column(UUID(as_uuid=True), ForeignKey('users.id'))
    source_platform    = Column(String(50), nullable=False)
    target_platform    = Column(String(50), nullable=False)
    source_playlist_id = Column(UUID(as_uuid=True), ForeignKey('playlists.id'))
    target_playlist_id = Column(UUID(as_uuid=True), ForeignKey('playlists.id'), nullable=True)
    status             = Column(String(50), default='pending')
    total_tracks       = Column(Integer, default=0)
    matched_tracks     = Column(Integer, default=0)
    failed_tracks      = Column(Integer, default=0)
    match_rate         = Column(Numeric(5, 2))
    error_log          = Column(JSONB)
    started_at         = Column(DateTime, default=datetime.utcnow)
    completed_at       = Column(DateTime)
    user            = relationship('User', back_populates='conversions')
    source_playlist = relationship('Playlist', foreign_keys=[source_playlist_id])
    target_playlist = relationship('Playlist', foreign_keys=[target_playlist_id])
