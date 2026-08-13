from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from auth.schemas import UserCreate, UserLogin, Token
from auth.service import AuthService
from auth.repository import UserRepository
from auth.security import verify_access_token, oauth2_scheme
from fastapi import HTTPException, status

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)
service = AuthService()
get_current_user = service.get_current_user

@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    return service.register(db, user)


@router.post("/login")
def login(user:UserLogin, db:Session = Depends(get_db)):
    return service.login(db,user)



@router.get("/profile")
def profile(current_user = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "is_active": current_user.is_active
    }