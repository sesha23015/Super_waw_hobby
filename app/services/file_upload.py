# app/services/file_upload.py
import os
import uuid
from pathlib import Path
from fastapi import UploadFile, HTTPException
from app.config import settings


def allowed_file(filename: str) -> bool:
    """
    Проверяет, разрешено ли загружать файл с таким расширением.
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in settings.ALLOWED_EXTENSIONS


def get_file_extension(filename: str) -> str:
    """
    Возвращает расширение файла в нижнем регистре.
    """
    return filename.rsplit('.', 1)[1].lower() if '.' in filename else ''


async def save_post_image(file: UploadFile) -> str:
    """
    Сохраняет изображение поста и возвращает путь к нему.
    
    Args:
        file: Загруженный файл
        
    Returns:
        str: URL для доступа к изображению
        
    Raises:
        HTTPException: Если файл невалиден
    """
    # Проверяем расширение
    if not file.filename or not allowed_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Недопустимый формат файла. Разрешены: {', '.join(settings.ALLOWED_EXTENSIONS)}"
        )
    
    # Проверяем размер (если указан в заголовках)
    if file.size and file.size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Файл слишком большой. Максимум: {settings.MAX_FILE_SIZE // (1024*1024)} MB"
        )
    
    # Генерируем уникальное имя файла
    file_ext = get_file_extension(file.filename)
    unique_filename = f"{uuid.uuid4()}.{file_ext}"
    
    # Создаём путь к файлу
    upload_dir = Path(settings.UPLOAD_DIR)
    upload_dir.mkdir(parents=True, exist_ok=True)  # Создаём папку, если нет
    
    file_path = upload_dir / unique_filename
    
    # Сохраняем файл
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при сохранении файла: {str(e)}")
    
    # Возвращаем URL (относительный путь)
    return f"{settings.STATIC_URL}/{unique_filename}"


def delete_image(image_url: str) -> bool:
    """
    Удаляет изображение по URL.
    
    Args:
        image_url: URL изображения
        
    Returns:
        bool: True если удалено, False если файл не найден
    """
    if not image_url:
        return False
    
    # Извлекаем имя файла из URL
    filename = image_url.split("/")[-1]
    file_path = Path(settings.UPLOAD_DIR) / filename
    
    if file_path.exists():
        file_path.unlink()  # Удаляем файл
        return True
    
    return False