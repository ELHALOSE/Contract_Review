from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from datetime import datetime 
from sqlalchemy import String, func, ForeignKey
from .Base import Base
from uuid import UUID
from sqlalchemy.dialects.postgresql import JSON


class User(Base):
    __tablename__ = "users"

    # Primary key
    id:Mapped[int]  = mapped_column(primary_key=True,autoincrement=True)

    # Core Credentials
    username:Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    email:Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    hashed_password:Mapped[str] = mapped_column(String(255), nullable=False)

    # Status Flags
    is_active:Mapped[bool] = mapped_column(default=True)

    #Roles
    role:Mapped[str] = mapped_column(String(255), default="user") 

    # Timestamps
    created_at:Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at:Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    # String representation for debugging
    def __repr__(self) -> str:
        return f"<User username={self.username!r} email={self.email!r}>"
    


class Contract(Base):
    __tablename__ = "contracts"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"),nullable=False)

    contract_name: Mapped[str] = mapped_column(String(100), nullable=False)

    s3_path: Mapped[str] = mapped_column(String(255), nullable=False)
    
    workflow_id: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    review_status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False
    )

    review_result = mapped_column(
        JSON,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    def __repr__(self) -> str:
        return f"<Contract contract_name={self.contract_name!r} user_id={self.user_id!r}>"
