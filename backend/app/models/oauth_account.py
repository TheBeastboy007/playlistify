import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.db.base import Base
 
class OAuthAccount(Base):
    __tablename__ = 'oauth_accounts'
    id               = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id          = Column(UUID(as_uuid=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    platform         = Column(String(50), nullable=False)
    platform_user_id = Column(String(255), nullable=False)
    access_token     = Column(Text, nullable=False)
    refresh_token    = Column(Text)
    expires_at       = Column(DateTime)
    scope            = Column(Text)
    created_at       = Column(DateTime, default=datetime.utcnow)
    updated_at       = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    user = relationship('User', back_populates='oauth_accounts')
    __table_args__ = (UniqueConstraint('user_id', 'platform'),)
