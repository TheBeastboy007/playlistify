import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base
 
class User(Base):
    __tablename__ = 'users'
    id              = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email           = Column(String(255), unique=True, nullable=False, index=True)
    username        = Column(String(100), unique=True, nullable=False)
    hashed_password = Column(String(255))
    full_name       = Column(String(255))
    avatar_url      = Column(Text)
    is_active       = Column(Boolean, default=True)
    is_verified     = Column(Boolean, default=False)
    is_admin        = Column(Boolean, default=False)
    plan            = Column(String(50), default='free')
    created_at      = Column(DateTime, default=datetime.utcnow)
    updated_at      = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
 
    oauth_accounts = relationship('OAuthAccount', back_populates='user', cascade='all, delete-orphan')
    playlists      = relationship('Playlist', back_populates='user', cascade='all, delete-orphan')
    conversions    = relationship('Conversion', back_populates='user')