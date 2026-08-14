from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from auth.schemas import UserCreate, UserLogin, Token, UserResponse, UpdateUser
from auth.service import AuthService
from auth.repository import UserRepository
from auth.security import verify_access_token, oauth2_scheme
from fastapi import HTTPException, status
from auth.dependencies import require_admin, require_role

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

@router.get("/admin-test")
def admin_test(current_user = Depends(require_role("admin"))):
    return {
        "message": "You have admin access!",
        "username": current_user.username
    }


@router.get("/users")
def get_users(db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    users = service.get_all_users(db)
    return users


@router.get("/users/{user_id}")
def get_user_id(user_id : int,
                db: Session = Depends(get_db), 
                current_user = Depends(require_role("admin"))):
    
    user_id = service.get_user_by_id(db, user_id)

    return user_id

@router.put("/users/update/{user_id}")
def update_user(user_id : int,
                updated_user: UpdateUser,
                db: Session = Depends(get_db), 
                current_user = Depends(require_role("admin"))):
    
    updated_user = service.update_user(db, user_id, updated_user)

    return updated_user

@router.delete("/users/{user_id}")
def delete_user(
                user_id : int,
                db: Session = Depends(get_db), 
                current_user = Depends(require_role("admin"))):

    deleted_user = service.delete_users(db, user_id)

    return deleted_user
