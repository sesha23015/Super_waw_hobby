# app/routes/__init__.py
from app.routes.users import router as users_router
from app.routes.posts import router as posts_router

__all__ = ["users_router", "posts_router"]