# app/routes/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.hobby_stats import HobbyStats
from app.schemas.user import (
    UserCreate,
    UserUpdate,
    UserResponse,
    UserProfileResponse,
    HobbyStatsCreate,
)
from app.schemas.post import PostResponse

router = APIRouter(prefix="/users", tags=["Users"])


def hash_password(password: str) -> str:
    """
    Хэширует пароль.
    В продакшене используйте bcrypt или passlib!
    """
    # Простой хэш для примера (НЕ используйте в продакшене!)
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register_user(user_data: UserCreate, db: Session = Depends(get_db)):
    """
    Регистрация нового пользователя.
    
    Создаёт пользователя и пустую статистику хобби.
    """
    # Проверяем, не занят ли login или email
    existing_user = db.query(User).filter(
        (User.login == user_data.login) | (User.email == user_data.email)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пользователь с таким login или email уже существует"
        )
    
    # Создаём пользователя
    db_user = User(
        login=user_data.login,
        name=user_data.name,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        status=user_data.status,
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Создаём пустую статистику хобби
    hobby_stats = HobbyStats(user_id=db_user.id)
    db.add(hobby_stats)
    db.commit()
    
    return db_user


@router.get("/{user_id}", response_model=UserProfileResponse)
async def get_user_profile(
    user_id: str,
    include_private_posts: bool = False,
    db: Session = Depends(get_db)
):
    """
    Получение профиля пользователя по ID.
    
    Args:
        user_id: UUID пользователя
        include_private_posts: Показывать ли приватные посты (по умолчанию False)
    """
    # Ищем пользователя
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Обновляем last_seen
    user.last_seen = datetime.utcnow()
    db.commit()
    
    # Получаем посты
    posts_query = db.query(Post).filter(Post.author_id == user_id)
    
    # Если не запрашиваются приватные, показываем только публичные
    if not include_private_posts:
        posts_query = posts_query.filter(Post.is_public == True)
    
    # Сортируем по дате создания (новые сначала)
    posts = posts_query.order_by(Post.created_at.desc()).all()
    
    # Считаем количество постов
    all_posts_count = db.query(Post).filter(Post.author_id == user_id).count()
    public_posts_count = db.query(Post).filter(
        Post.author_id == user_id,
        Post.is_public == True
    ).count()
    
    # Создаём ответ с постами
    profile_data = {
        "id": user.id,
        "login": user.login,
        "name": user.name,
        "email": user.email,
        "status": user.status,
        "avatar_url": user.avatar_url,
        "is_active": user.is_active,
        "created_at": user.created_at,
        "last_seen": user.last_seen,
        "hobby_stats": user.hobby_stats,
        "posts": posts,
        "total_posts": all_posts_count,
        "public_posts_count": public_posts_count,
    }
    
    return profile_data


@router.patch("/{user_id}/update", response_model=UserResponse)
async def update_user_profile(
    user_id: str,
    user_data: UserUpdate,
    db: Session = Depends(get_db)
):
    """
    Обновление профиля пользователя.
    """
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Обновляем поля
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return user


@router.patch("/{user_id}/hobby-stats", response_model=HobbyStatsResponse)
async def update_hobby_stats(
    user_id: str,
    stats_data: HobbyStatsCreate,
    db: Session = Depends(get_db)
):
    """
    Обновление статистики хобби пользователя.
    
    Здесь пользователь указывает:
    - Название хобби
    - Уровень
    - Стрик (дни подряд)
    - Цель
    """
    # Проверяем пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Получаем или создаём статистику
    stats = db.query(HobbyStats).filter(HobbyStats.user_id == user_id).first()
    
    if not stats:
        stats = HobbyStats(user_id=user_id)
        db.add(stats)
    
    # Обновляем поля
    update_data = stats_data.model_dump(exclude_unset=True)
    
    # Если обновляется streak, проверяем на лучший
    if "streak" in update_data:
        if update_data["streak"] > stats.best_streak:
            stats.best_streak = update_data["streak"]
    
    # Применяем обновления
    for field, value in update_data.items():
        setattr(stats, field, value)
    
    # Обновляем дату последней активности
    stats.last_activity_date = datetime.utcnow()
    
    # Если есть прогресс цели, обновляем total_days
    if "goal_progress" in update_data:
        stats.total_days = update_data["goal_progress"]
    
    db.commit()
    db.refresh(stats)
    
    return stats


# Импортируем Post здесь, чтобы избежать циклического импорта
from app.models.post import Post