from fastapi import APIRouter, Response

from app.core.database import SessionDep
from app.domains.item.models import CreateItem, UpdateItem
from app.domains.item.service import create, delete, update

router = APIRouter()


@router.post("/")
def create_item(item: CreateItem, session: SessionDep, response: Response):
    item_id, name = create(session, item)
    return {"success": True, "item_id": item_id, "name": name}


@router.patch("/{item_id}")
def update_item(item_id: int, item_info: UpdateItem, session: SessionDep):
    return update(session, item_id, item_info)


@router.delete("/{item_id}")
def delete_item(item_id: int, session: SessionDep):
    return delete(session, item_id)
