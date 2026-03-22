# from .user import (
#     UserCreate,
#     UserResponse,
#     UserLogin,
# )

# Оставляем пока только то, что точно работает:
from .hobby import HobbyCreate, HobbyUpdate, HobbyResponse
from .token import Token, TokenData

__all__ = [
    "HobbyCreate",
    "HobbyUpdate", 
    "HobbyResponse",
    # "Hobby",  ← закомментируй или удали
    # ...остальные
]