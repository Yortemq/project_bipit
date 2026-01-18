from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import Base, created_at, intpk
from app.domains.auth.models import UserId
from app.domains.item.models import CreateItem, GetItem, ItemBase


class ShoppingList(Base):
    __tablename__ = "shopping_lists"

    # TODO
    list_id: Mapped[intpk]
    title: Mapped[str]
    created_at: Mapped[created_at]
    category: Mapped[str | None]
    user_id: Mapped[int]
    items = relationship("Item", back_populates="list", cascade="all, delete")

    users: Mapped[list["User"]] = relationship(back_populates="shopping_lists", secondary="shopping_lists_to_users")

class ShoppingListsToUsers(Base):
    __tablename__ = "shopping_lists_to_users"
    shopping_list_id: Mapped[int] = mapped_column(
        ForeignKey("shopping_lists.list_id", ondelete="CASCADE"),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id", ondelete="CASCADE"),
        primary_key=True,
    )


# Pydantic


class ListBase(BaseModel):
    list_id: int
    title: str
    finally_price: int  # TODO
    created_at: datetime
    category: str | None = None
    user_id: UserId
    products: list[ItemBase] = []


class GetGeneralInfoList(BaseModel):
    list_id: int
    title: str
    # finally_price: int
    created_at: datetime
    category: str | None = None
    user_id: UserId
    # items: list[GetItem]

    model_config = ConfigDict(from_attributes=True)


class GetFullListInfo(GetGeneralInfoList):
    list_id: int
    title: str
    # finally_price: int
    created_at: datetime
    category: str | None = None
    user_id: UserId
    items: list[GetItem]


class CreateList(BaseModel):
    title: str
    # finally_price: int
    category: str | None = None
    created_at: datetime = datetime.now()
    items: list[CreateItem] = Field(exclude=True)


class UpdateList(BaseModel):
    title: str | None = None
    # finally_price: int
    category: str | None = None
    # items: list[UpdateItem] | None = Field(None, exclude=True)