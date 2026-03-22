# app/schemas/hobby.py
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# 🔹 Базовый класс (если нужен)
class Hobby(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    category: str
    
    class Config:
        from_attributes = True

# 🔹 Для создания
class HobbyCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    category: str = Field(..., max_length=50)

# 🔹 Для обновления
class HobbyUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    category: Optional[str] = Field(None, max_length=50)

# 🔹 Для ответа (с ID и датами)
class HobbyResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    category: str
    owner_id: int
    created_at: datetime
    image_url: Optional[str] = None
    
    class Config:
        from_attributes = True