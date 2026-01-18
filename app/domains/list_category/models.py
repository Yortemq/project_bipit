from datetime import datetime

from pydantic import BaseModel
from sqlalchemy.orm import Mapped, mapped_column

from app.core.base_model import Base, created_at, intpk


class Category(Base):
    __tablename__ = "items"
    # TODO Можно вынести дату создания в переходную таблицу
    category_id: Mapped[intpk]
    name: Mapped[str]
    user_id: Mapped[str] = mapped_column(nullable=True)

# Pydantic
class CategoryBase(BaseModel):
    category_id: int
    name: str
    user_id: int
