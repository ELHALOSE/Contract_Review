from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from db.database import get_db
from auth.schemas import UserCreate, UserLogin, Token, UserResponse, UpdateUser, ContractCreate, ContractResponse
from auth.service import AuthService, ContractService
from auth.repository import UserRepository
from auth.security import verify_access_token, oauth2_scheme
from fastapi import HTTPException, status
from auth.dependencies import require_admin, require_role

router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

contract = APIRouter(
    prefix="/contracts",
    tags=["Contracts"]
)


#Create an instance of the AuthService and ContractService
service = AuthService()
get_current_user = service.get_current_user
contract_Service = ContractService()



#Register
@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    return service.register(db, user)

#Login
@router.post("/login")
def login(user:UserLogin, db:Session = Depends(get_db)):
    return service.login(db,user)


#Get current user profile
@router.get("/profile")
def profile(current_user = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "is_active": current_user.is_active
    }

#Get current user profile
@router.get("/admin-test")
def admin_test(current_user = Depends(require_role("admin"))):
    return {
        "message": "You have admin access!",
        "username": current_user.username
    }


#Get all users (admin only)
@router.get("/users")
def get_users(db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    users = service.get_all_users(db)
    return users

#Get user by ID (admin only)
@router.get("/users/{user_id}")
def get_user_id(user_id : int,
                db: Session = Depends(get_db), 
                current_user = Depends(require_role("admin"))):
    
    user_id = service.get_user_by_id(db, user_id)

    return user_id

#Update user by ID (admin only)
@router.put("/users/update/{user_id}")
def update_user(user_id : int,
                updated_user: UpdateUser,
                db: Session = Depends(get_db), 
                current_user = Depends(require_role("admin"))):
    
    updated_user = service.update_user(db, user_id, updated_user)

    return updated_user

#Delete user by ID (admin only)
@router.delete("/users/{user_id}")
def delete_user(
                user_id : int,
                db: Session = Depends(get_db), 
                current_user = Depends(require_role("admin"))):

    deleted_user = service.delete_users(db, user_id)

    return deleted_user

# *************************************************************************
# Contract Routes
@contract.post("/")
def create_contract(contract: ContractCreate, db: Session = Depends(get_db), current_user = Depends(require_role("admin","user"))):
    return contract_Service.create_contract(db, current_user.id, contract.s3_path, contract.contract_name)

#Get contracts by user ID 
@contract.get("/")
def get_contracts_by_user_id(db: Session = Depends(get_db), current_user = Depends(require_role("user"))):
    contracts = contract_Service.get_my_contracts(db, current_user.id)
    return contracts

#Get contract by ID (only Admin)
@contract.get("/{contract_id}")
def get_contract_by_id(contract_id: int, db: Session = Depends(get_db), current_user = Depends(require_role("admin"))):
    contract = contract_Service.get_contract_by_id(db, contract_id)
    return contract

@contract.post("/{contract_id}/review")
async def review_contract(contract_id: int, db: Session = Depends(get_db),current_user = Depends(require_role("admin", "user"))):
    return await contract_Service.review_contract(
        db,
        contract_id,
        current_user
    )

@contract.get("/{contract_id}/review")
async def get_contract_review_result(contract_id: int, db: Session = Depends(get_db), current_user = Depends(require_role("admin", "user"))):
    return await contract_Service.get_contract_review_result(
        db,
        contract_id,
        current_user
    )