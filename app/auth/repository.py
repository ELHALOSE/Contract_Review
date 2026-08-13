from sqlalchemy.orm import Session
from auth.models import User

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


    def update_user(self, db: Session, user: User):
        pass

    def delete_user(self, db: Session, user: User):
        pass