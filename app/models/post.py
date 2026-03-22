# app/models/post.py
from sqlalchemy import Column, String, Boolean, DateTime, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base
import uuid

class Post(Base):
    """
    Модель поста пользователя.
    Хранит посты с текстом, картинками и статистикой.
    """
    __tablename__ = "posts"
    
    # Primary Key
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    
    # Связь с автором
    author_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    
    # Контент поста
    text = Column(Text, nullable=True)  # Текст поста (может быть пустым, если только картинка)
    image_url = Column(String(500), nullable=True)  # Ссылка на изображение
    
    # Видимость
    is_public = Column(Boolean, default=True)  # Публичный или приватный
    
    # Статистика
    likes_count = Column(Integer, default=0)  # Количество лайков
    comments_count = Column(Integer, default=0)  # Количество комментариев (пока не реализуем)
    
    # Время
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    author = relationship("User", back_populates="posts")
    likes = relationship("Like", back_populates="post", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Post {self.id} by {self.author_id}>"


class Like(Base):
    """
    Модель лайка.
    Хранит информацию о том, кто кому поставил лайк.
    """
    __tablename__ = "likes"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Кто поставил лайк
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    
    # Какому посту
    post_id = Column(String, ForeignKey("posts.id"), nullable=False)
    
    # Время
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Связи
    post = relationship("Post", back_populates="likes")
    # Примечание: не делаем обратную связь с User, чтобы не усложнять
    
    # Уникальность: один пользователь может лайкнуть пост только один раз
    __table_args__ = (
        # Ограничение на уровне базы данных
        # (нужно будет создать через миграцию или вручную)
    )
    
    def __repr__(self):
        return f"<Like by {self.user_id} on post {self.post_id}>"