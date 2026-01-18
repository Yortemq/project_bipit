from datetime import datetime

from pydantic import BaseModel
from sqlalchemy import Column, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.base_model import Base, created_at, intpk


class Item(Base):
    __tablename__ = "items"
    # TODO Можно вынести количество и дату создания в переходную таблицу
    item_id: Mapped[intpk]
    name: Mapped[str]
    created_at: Mapped[created_at]
    price: Mapped[int] = mapped_column(nullable=True)
    count: Mapped[str] = mapped_column(nullable=True)
    is_noted: Mapped[bool] = mapped_column(default=False)
    list_id = Column(Integer, ForeignKey("shopping_lists.list_id"))
    list = relationship("ShoppingList", back_populates="items", passive_deletes=True)


# Pydantic


class ItemBase(BaseModel):
    item_id: int
    name: str
    price: int | None  # TODO
    count: int
    created_at: datetime


class GetItem(BaseModel):
    item_id: int
    name: str
    price: int | None  # TODO
    count: int
    is_noted: bool
    created_at: datetime


class CreateItem(BaseModel):
    name: str = "name1"
    price: int | None = 1
    count: int = 1
    list_id: int
    created_at: datetime = datetime.now()


class UpdateItem(BaseModel):
    name: str | None
    count: int | None
    price: int | None
    is_noted: bool | None
