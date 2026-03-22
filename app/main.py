# app/main.py
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path

from app.database import engine, Base
from app.routes.users import router as users_router
from app.routes.posts import router as posts_router
from app.config import settings

# Создаём таблицы в базе данных
# В продакшене используйте Alembic для миграций!
Base.metadata.create_all(bind=engine)

# Создаём приложение FastAPI
app = FastAPI(
    title="Hobby Profile API",
    description="API для профиля пользователя с хобби, постами и лайками",
    version="1.0.0"
)

# Настраиваем CORS (разрешаем запросы с фронтенда)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # В продакшене укажите конкретные домены!
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Монтируем статику для обслуживания картинок
static_path = Path(settings.UPLOAD_DIR)
static_path.mkdir(parents=True, exist_ok=True)

app.mount(
    settings.STATIC_URL,
    StaticFiles(directory=str(static_path)),
    name="post_images"
)

# Подключаем роуты
app.include_router(users_router, prefix="/api/v1")
app.include_router(posts_router, prefix="/api/v1")


@app.get("/")
async def root():
    """
    Корневой эндпоинт.
    """
    return {
        "message": "Hobby Profile API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """
    Проверка здоровья API.
    """
    return {"status": "ok"}