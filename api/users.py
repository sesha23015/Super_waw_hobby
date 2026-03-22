from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from app.schemas import UserCreate, UserResponse
from app.services.users import UserService
from database import get_db
from sqlalchemy.orm import Session
from models import User as UserModel

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
def create_user(user: UserCreate, db: Session = Depends(get_db)) -> User:
    service = UserService(db)
    try:
        return service.create_user(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Login or email already exists")

@router.get("/me", response_model=User)
def get_current_user(db: Session = Depends(get_db)) -> User:
    users = db.query(UserModel).limit(1).all()
    if not users:
        raise HTTPException(status_code=404, detail="No users found")
    return User.model_validate(users[0])

@router.post("/users", response_model=UserResponse)
def create_user(user: UserCreate):
    # user уже валидирован Pydantic!
    return {"id": 1, "username": user.username, "email": user.email}

@router.post("/hobbies", response_model=HobbyResponse)
def create_hobby(hobby: HobbyCreate, current_user: UserResponse):
    # hobby валидирован, current_user — текущий пользователь
    return {"id": 1, "title": hobby.title, "owner_id": current_user.id}