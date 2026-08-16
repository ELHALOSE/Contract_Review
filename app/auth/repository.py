from sqlalchemy.orm import Session
from auth.models import User, Contract
from auth.schemas import UpdateUser
from auth.security import hash_password

class UserRepository:

    def get_by_email(self, db: Session, email: str):
        return db.query(User).filter(User.email == email).first()

    def get_by_id(self, db: Session, user_id: int):
        return db.query(User).filter(User.id == user_id).first()

    def get_by_username(self, db: Session, username: str):
        return db.query(User).filter(User.username == username).first()

    def create_user(self, db: Session, username: str, email: str, hashed_password: str):
        db_user = User( 
            username=username,
            email=email,
            hashed_password=hashed_password,
        )

        db.add(db_user)
        db.commit()
        db.refresh(db_user)

        return db_user
    
    def get_all_user(self, db: Session):
        return db.query(User).all()


    def update_user(self, db: Session, user_id: int, updated_user: UpdateUser):
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return {
                "message": "User not found"
            }

        db_user.username = updated_user.username
        db_user.email = updated_user.email
        db_user.hashed_password = hash_password(updated_user.password)
        db_user.role = updated_user.role
        db_user.is_active = updated_user.is_active

        db.commit()
        db.refresh(db_user)

        return db_user

    def delete_user(self, db: Session, user_id: int):
        db_user = db.query(User).filter(User.id == user_id).first()
        if not db_user:
            return None

        db.delete(db_user)
        db.commit()

        return db_user


class ContractRepository:

    def create_contract(self, db: Session, user_id: int, s3_path: str, contract_name: str):
        db_contract = Contract(
            user_id=user_id,
            s3_path=s3_path,
            contract_name=contract_name,
            
        )
        db.add(db_contract)
        db.commit()
        db.refresh(db_contract)
        return db_contract

    def get_my_contracts(self, db: Session, user_id: int):
        return db.query(Contract).filter(Contract.user_id == user_id).all()

    def get_contract_by_id(self, db: Session, contract_id: int):
        return db.query(Contract).filter(Contract.id == contract_id).first()

    def update_workflow_id(self, db: Session, contract_id: int, workflow_id: str):
        db_contract = self.get_contract_by_id(db, contract_id)
        if not db_contract:
            return None

        db_contract.workflow_id = workflow_id
        db.commit()
        db.refresh(db_contract)

        return db_contract

    def update_review_status(self, db: Session, contract_id: int, review_status: str):
        db_contract = self.get_contract_by_id(db, contract_id)
        if not db_contract:
            return None

        db_contract.review_status = review_status
        db.commit()
        db.refresh(db_contract)

        return db_contract


    def update_review_result(self, db: Session, contract_id: int, review_result: str):
        contract = self.get_contract_by_id(db, contract_id)
        if not contract:
            return None
        contract.review_result = review_result

        db.commit()
        db.refresh(contract)

        return contract