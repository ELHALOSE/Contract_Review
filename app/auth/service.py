from sqlalchemy.orm import Session
from auth.schemas import UserCreate, UserResponse, UserLogin, UpdateUser
from auth.repository import UserRepository, ContractRepository
from auth.security import hash_password, create_access_token, verify_password
from fastapi import HTTPException, status
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from auth.security import verify_access_token
from db.database import get_db
from auth.security import oauth2_scheme 
from auth.models import Contract
from temporal_service.temporal_service import TemporalService




class AuthService:
    #1.(Dependency Injection) Object of UserRepository
    def __init__(self):
        self.repository = UserRepository()


    def register(self,db: Session, user: UserCreate):
        #1.(Validation)
        existing_user = self.repository.get_by_email(db, user.email)

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        existing_username = self.repository.get_by_username(db, user.username)
        if existing_username:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already taken"
            )   

        #2.(Hashing)
        hashed_password = hash_password(user.password)

        #3.(Create User)
        new_user = self.repository.create_user(db, user.username, user.email, hashed_password)

        #4.(Generate Token)
        token = create_access_token(data={"sub": new_user.id, "email": new_user.email})

        return {
            "user": UserResponse.model_validate(new_user),
            "access_token": token,
            "token_type": "bearer"
        }



    def login(self, db: Session, user: UserLogin):

        # 1. ابحث عن اليوزر
        db_user = self.repository.get_by_email(db, user.email)

        if not db_user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # 2. تأكد من الباسورد
        if not verify_password(
            user.password,
            db_user.hashed_password
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password"
            )

        # 3. اعمل Token
        token = create_access_token(
            data={
                "sub": str(db_user.id),
                "email": db_user.email
            }
        )

        return {
            "user": UserResponse.model_validate(db_user),
            "access_token": token,
            "token_type": "bearer"
        }
    

    oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

    def get_current_user(self,db: Session = Depends(get_db),token: str = Depends(oauth2_scheme),):
        payload = verify_access_token(token)
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token",
                headers={"WWW-Authenticate": "Bearer"},
            )
        user_id = int(payload["sub"])
        user = self.repository.get_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user

    def get_all_users(self, db: Session):
        return self.repository.get_all_user(db)


    def get_user_by_id(self, db: Session, user_id: int):
        user =  self.repository.get_by_id(db, user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user

    def update_user(self, db: Session, user_id: int, updated_user: UpdateUser):
        user_update = self.repository.update_user(db, user_id, updated_user)
        if not user_update:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return user_update


    def delete_users(self, db: Session, user_id: int):
        deleted_user = self.repository.delete_user(db, user_id)
        if not deleted_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )
        return {
            "message": "User deleted successfully"
        }




class ContractService:
    def __init__(self):
        self.repository = ContractRepository()
        self.temporal_service = TemporalService()

    def create_contract(self, db: Session, user_id: int, s3_path: str, contract_name: str):
        new_contract = self.repository.create_contract(db, user_id, s3_path, contract_name)
        if not new_contract:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Failed to create contract"
            )
        return {
            "message": "Contract created successfully",
            "contract": {
                "id": new_contract.id,
                "user_id": new_contract.user_id,
                "contract_name": new_contract.contract_name,
                "s3_path": new_contract.s3_path,
            }
        }
    
    def get_my_contracts(self, db: Session, user_id: int):
        contract_user_id = self.repository.get_my_contracts(db, user_id)
        if not contract_user_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No contracts found for this user"
            )
        return contract_user_id


    def get_contract_by_id(self,db: Session, contract_id: int):
        contract = self.repository.get_contract_by_id(db, contract_id)
        if not contract:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contract not found"
            )
        return {
            "id": contract.id,
            "user_id": contract.user_id,
            "contract_name": contract.contract_name,
            "s3_path": contract.s3_path,
        }


    async def review_contract(self, db: Session, contract_id: int, current_user):
        contract = self.repository.get_contract_by_id(db, contract_id)

        if not contract:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contract not found"
            )

        # User can review only his own contract
        if current_user.role != "admin":
            if contract.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to review this contract"
                )

        # Start Temporal Workflow
        result = await self.temporal_service.start_contract_review(
            [contract.s3_path]
        )

        workflow_id = result["workflow_id"]

        # Save workflow ID
        self.repository.update_workflow_id(
            db,
            contract.id,
            workflow_id
        )

        # Update status
        self.repository.update_review_status(
            db,
            contract.id,
            "processing"
        )

        return {
            "message": "Contract review started successfully",
            "contract_id": contract.id,
            "workflow_id": workflow_id,
            "review_status": "processing"
        }


    async def get_contract_review_result(self, db: Session, contract_id: int, current_user):
        contract = self.repository.get_contract_by_id(db, contract_id)

        if not contract:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Contract not found"
            )

        # User can review only his own contract
        if current_user.role != "admin":
            if contract.user_id != current_user.id:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="You do not have permission to view this contract review result"
                )

        # Get Temporal Workflow Result
        result = await self.temporal_service.get_contract_review_result(
            contract.workflow_id
        )

        # Update status and result in DB
        if not result:
            self.repository.update_review_status(
                db,
                contract.id,
                "failed"
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to get contract review result"
            )

        
        self.repository.update_review_status(
            db,
            contract.id,
            "completed"
        )
        # Update status
        self.repository.update_review_result(
            db,
            contract.id,
            result
        )

        return {
            "message": "Contract review completed successfully",
            "contract_id": contract.id,
            "workflow_id": contract.workflow_id,
            "review_status": "completed",
            "review_result": result["report"]
        }