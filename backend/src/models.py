from datetime import datetime, UTC
from typing import Annotated, TypeVar, ClassVar

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

intpk = Annotated[int, mapped_column(primary_key=True)]
str_50 = Annotated[str, 50]
str_100 = Annotated[str, 100]


class Base(DeclarativeBase):
    type_annotation_map: ClassVar[dict] = {str_50: String(50), str_100: String(100)}


class User(Base):
    __tablename__ = "users"
    id: Mapped[intpk]
    username: Mapped[str_50]
    email: Mapped[str_100]
    password: Mapped[str_50]
    family_id: Mapped[int | None] = mapped_column(
        ForeignKey(column="families.id", ondelete="SET NULL"), nullable=True
    )
    is_admin: Mapped[bool] = mapped_column(default=False)

    family: Mapped[Family | None] = relationship(
        "Family", back_populates="users", foreign_keys=[family_id]
    )

    transactions: Mapped[list[Transaction]] = relationship(
        "Transaction", back_populates="user", foreign_keys="[Transaction.user_id]"
    )


class Family(Base):
    __tablename__ = "families"
    id: Mapped[intpk]
    name: Mapped[str_50]
    admin_id: Mapped[int] = mapped_column(ForeignKey(column="users.id"), nullable=True)
    is_active: Mapped[bool]

    admin: Mapped[User] = relationship("User", foreign_keys=[admin_id])

    users: Mapped[list[User]] = relationship(
        "User", back_populates="family", foreign_keys=[User.family_id]
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[intpk]
    user_id: Mapped[int] = mapped_column(ForeignKey(column="users.id"))
    category: Mapped[str_50]
    amount: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.now(UTC), nullable=False
    )

    user: Mapped[User] = relationship(
        "User", back_populates="transactions", foreign_keys=[user_id]
    )


ModelType = TypeVar("ModelType", bound=Base)
