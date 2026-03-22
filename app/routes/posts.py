# app/routes/posts.py
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional, List
from datetime import datetime

from app.database import get_db
from app.models.post import Post, Like
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate, PostResponse, LikeResponse
from app.services.file_upload import save_post_image, delete_image

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post("/create", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    author_id: str = Form(...),
    text: Optional[str] = Form(None),
    is_public: bool = Form(True),
    image: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    """
    Создание нового поста.
    
    Args:
        author_id: ID автора поста
        text: Текст поста (опционально)
        is_public: Публичный ли пост
        image: Изображение для поста (опционально)
    """
    # Проверяем существование автора
    author = db.query(User).filter(User.id == author_id).first()
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Автор не найден"
        )
    
    # Если нет ни текста, ни картинки - ошибка
    if not text and not image:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Пост должен содержать текст или изображение"
        )
    
    # Сохраняем изображение, если есть
    image_url = None
    if image:
        image_url = await save_post_image(image)
    
    # Создаём пост
    db_post = Post(
        author_id=author_id,
        text=text,
        image_url=image_url,
        is_public=is_public,
    )
    
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    
    # Добавляем имя автора для ответа
    post_data = {
        "id": db_post.id,
        "author_id": db_post.author_id,
        "author_name": author.name,
        "text": db_post.text,
        "image_url": db_post.image_url,
        "is_public": db_post.is_public,
        "likes_count": db_post.likes_count,
        "created_at": db_post.created_at,
        "updated_at": db_post.updated_at,
        "is_liked_by_current_user": False,
    }
    
    return post_data


@router.get("/{post_id}", response_model=PostResponse)
async def get_post(post_id: str, db: Session = Depends(get_db)):
    """
    Получение поста по ID.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    # Получаем имя автора
    author = db.query(User).filter(User.id == post.author_id).first()
    
    post_data = {
        "id": post.id,
        "author_id": post.author_id,
        "author_name": author.name if author else None,
        "text": post.text,
        "image_url": post.image_url,
        "is_public": post.is_public,
        "likes_count": post.likes_count,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
        "is_liked_by_current_user": False,
    }
    
    return post_data


@router.get("/user/{user_id}", response_model=List[PostResponse])
async def get_user_posts(
    user_id: str,
    include_private: bool = False,
    db: Session = Depends(get_db)
):
    """
    Получение всех постов пользователя.
    
    Args:
        user_id: ID пользователя
        include_private: Включать ли приватные посты
    """
    # Проверяем пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Получаем посты
    posts_query = db.query(Post).filter(Post.author_id == user_id)
    
    if not include_private:
        posts_query = posts_query.filter(Post.is_public == True)
    
    posts = posts_query.order_by(Post.created_at.desc()).all()
    
    # Формируем ответ
    result = []
    for post in posts:
        result.append({
            "id": post.id,
            "author_id": post.author_id,
            "author_name": user.name,
            "text": post.text,
            "image_url": post.image_url,
            "is_public": post.is_public,
            "likes_count": post.likes_count,
            "created_at": post.created_at,
            "updated_at": post.updated_at,
            "is_liked_by_current_user": False,
        })
    
    return result


@router.patch("/{post_id}/update", response_model=PostResponse)
async def update_post(
    post_id: str,
    post_data: PostUpdate,
    db: Session = Depends(get_db)
):
    """
    Обновление поста.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    # Обновляем поля
    update_data = post_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(post, field, value)
    
    db.commit()
    db.refresh(post)
    
    # Получаем имя автора
    author = db.query(User).filter(User.id == post.author_id).first()
    
    return {
        "id": post.id,
        "author_id": post.author_id,
        "author_name": author.name if author else None,
        "text": post.text,
        "image_url": post.image_url,
        "is_public": post.is_public,
        "likes_count": post.likes_count,
        "created_at": post.created_at,
        "updated_at": post.updated_at,
        "is_liked_by_current_user": False,
    }


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(post_id: str, db: Session = Depends(get_db)):
    """
    Удаление поста.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    # Удаляем изображение, если есть
    if post.image_url:
        delete_image(post.image_url)
    
    # Удаляем пост (лайки удалятся каскадом)
    db.delete(post)
    db.commit()
    
    return None


# === ЛАЙКИ ===

@router.post("/{post_id}/like", response_model=LikeResponse)
async def like_post(
    post_id: str,
    user_id: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Поставить лайк посту.
    
    Args:
        post_id: ID поста
        user_id: ID пользователя, который лайкает
    """
    # Проверяем пост
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    # Проверяем пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пользователь не найден"
        )
    
    # Проверяем, не лайкнул ли уже
    existing_like = db.query(Like).filter(
        Like.post_id == post_id,
        Like.user_id == user_id
    ).first()
    
    if existing_like:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Вы уже лайкнули этот пост"
        )
    
    # Создаём лайк
    like = Like(
        user_id=user_id,
        post_id=post_id,
    )
    
    # Увеличиваем счётчик лайков
    post.likes_count += 1
    
    db.add(like)
    db.commit()
    db.refresh(like)
    
    return like


@router.delete("/{post_id}/unlike", status_code=status.HTTP_204_NO_CONTENT)
async def unlike_post(
    post_id: str,
    user_id: str,
    db: Session = Depends(get_db)
):
    """
    Убрать лайк с поста.
    """
    # Ищем лайк
    like = db.query(Like).filter(
        Like.post_id == post_id,
        Like.user_id == user_id
    ).first()
    
    if not like:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Лайк не найден"
        )
    
    # Уменьшаем счётчик
    post = db.query(Post).filter(Post.id == post_id).first()
    if post:
        post.likes_count = max(0, post.likes_count - 1)
    
    # Удаляем лайк
    db.delete(like)
    db.commit()
    
    return None


@router.get("/{post_id}/likes", response_model=List[LikeResponse])
async def get_post_likes(post_id: str, db: Session = Depends(get_db)):
    """
    Получить все лайки поста.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Пост не найден"
        )
    
    likes = db.query(Like).filter(Like.post_id == post_id).all()
    return likes