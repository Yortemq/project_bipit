from collections.abc import Sequence

from pydantic import BaseModel, ConfigDict, EmailStr
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import Base, created_at, intpk

type Role = str
type UserId = int


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[intpk]
    username: Mapped[str] = mapped_column(String(30))
    email: Mapped[str] = mapped_column(String(150), unique=True, nullable=False)
    role: Mapped[Role]
    created_at: Mapped[created_at]
    full_name: Mapped[str]
    password: Mapped[str]

    shopping_lists: Mapped[list["ShoppingList"]] = relationship(back_populates="users", secondary="shopping_lists_to_users")


# Pydantic models


class UserGet(BaseModel):
    """Модель пользователя с базовыми полями"""

    username: str
    email: EmailStr
    full_name: str


class UserGetWithRole(UserGet):
    model_config = ConfigDict(from_attributes=True)
    user_id: UserId
    role: Role


class UserBase(UserGet):
    password: str


class UserCreate(UserBase):
    role: Role = "user"


class UserUpdate(BaseModel):
    username: str | None = None
    email: EmailStr | None = None
    full_name: str | None = None
    password: str | None = None
    new_password: str | None = None
    roles: Sequence[Role] | None = None


class UserLogin(BaseModel):
    """Модель для входа в систему"""

    login: EmailStr
    password: str

class UserEmail(BaseModel):
    email: EmailStr
