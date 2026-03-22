# app/models/user.py
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import uuid

class User(Base):
    """
    Модель пользователя.
    Хранит основную информацию о пользователе и его хобби.
    """
    __tablename__ = "users"
    
    # Primary Key - уникальный идентификатор (UUID)
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Основные данные
    login = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(100), nullable=True)  # Имя для отображения
    email = Column(String(255), unique=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    
    # Профиль
    status = Column(String(255), nullable=True)  # Статус (например, "В поиске вдохновения")
    avatar_url = Column(String(500), nullable=True)  # Ссылка на аватар
    
    # Статус аккаунта
    is_active = Column(Boolean, default=True)
    is_blocked = Column(Boolean, default=False)
    
    # Время
    created_at = Column(DateTime, default=datetime.utcnow)
    last_seen = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Когда был в сети
    
    # Связи с другими таблицами
    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")
    hobby_stats = relationship("HobbyStats", back_populates="user", cascade="all, delete-orphan", uselist=False)
    received_likes = relationship("Like", foreign_keys="Like.post_id", back_populates="post")
    
    def __repr__(self):
        return f"<User {self.login}>"