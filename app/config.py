# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    """Настройки приложения"""
    
    # База данных
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://user:pass@localhost/db")
    
    # Секретный ключ
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    
    # Папка для загрузки картинок
    UPLOAD_DIR: str = "app/static/posts"
    
    # URL для доступа к картинкам
    STATIC_URL: str = "/static/posts"
    
    # Максимальный размер файла (10 MB)
    MAX_FILE_SIZE: int = 10 * 1024 * 1024
    
    # Разрешённые расширения
    ALLOWED_EXTENSIONS: set = {"png", "jpg", "jpeg", "gif", "webp"}

settings = Settings()