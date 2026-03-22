from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

# 🔹 Для создания пользователя (что приходит от клиента)
class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)

# 🔹 Для обновления пользователя (все поля опциональны)
class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    password: Optional[str] = Field(None, min_length=8)

# 🔹 Для ответа (что возвращаем клиенту)
class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    created_at: datetime
    is_active: bool = True
    
    class Config:
        from_attributes = True  # Для работы с SQLAlchemy моделями

# 🔹 Для входа (логин/пароль)
class UserLogin(BaseModel):
    email: EmailStr
    password: str