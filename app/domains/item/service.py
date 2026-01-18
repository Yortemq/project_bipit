from fastapi import HTTPException

from app.domains.item.models import Item


def create(session, item):
    new_item = Item(**item.model_dump())
    session.add(new_item)
    session.flush()
    item_id, name = new_item.item_id, new_item.name
    session.commit()
    return item_id, name


def update(session, item_id: int, new_item):
    item = session.get(Item, item_id)

    if not item:
        raise HTTPException(404, "Item not found")

    for key, value in new_item:
        if value is not None:
            setattr(item, key, value)

    session.commit()
    return {"Success": True}


def delete(session, item_id: int):
    item = session.get(Item, item_id)

    if not item:
        raise HTTPException(404, "Item not found")

    session.delete(item)
    session.commit()
    return {"message": "Item was removed"}
