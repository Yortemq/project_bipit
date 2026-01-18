from fastapi import APIRouter, Depends, HTTPException  #  , Response

from app.core.database import SessionDep
from app.core.security import PermissionChecker
from app.domains.auth.models import UserGetWithRole
from app.domains.auth.service import get_current_user_from_token
from app.domains.item.models import CreateItem, GetItem, UpdateItem
from app.domains.item.service import create, delete, update

router = APIRouter()

# TODO
@router.post("/create_item")
@PermissionChecker(["user"])
def create_new_item(
    session: SessionDep, new_item: CreateItem, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    create(session, new_item, current_user.user_id)
    return {"success": True}

@router.get("/{item_id}", response_model=GetItem) 
@PermissionChecker(["user"])
def get_item(
    session: SessionDep,
    item_id: int,
    current_user: UserGetWithRole = Depends(get_current_user_from_token),
):
    item = get_by_id(session, item_id, current_user.user_id)
    if not item:
        raise HTTPException(404, "item_not_found")
    return item

@router.get("/", name="categories", response_model=list[GetItem])
@PermissionChecker(["user"])
def get_all_categories(
    session: SessionDep, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    # items = get_all(session, current_user.user_id)
    return {"success": True}

@router.patch("/{item_id}")
@PermissionChecker(["user"])
def update_item(
    session: SessionDep,
    item_id: int,
    new_item: UpdateItem,
    current_user: UserGetWithRole = Depends(get_current_user_from_token),
): 
    update(session, item_id, new_item, current_user.user_id)
@router.delete("/{item_id}")
@PermissionChecker(["user"])
def delete_item(
    session: SessionDep, item_id: int, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    delete(session, item_id, current_user.user_id)

# @router.get("/")
# def get_all_items(session: SessionDep):
#     items = get_all(session)
#     if not items:
#         raise HTTPException(404, detail="Users not found")
#     return {
#         "items": [
#             {"item_id": item.item_id, "name": item.name, "email": item.email, "full_name": item.full_name}
#             for item in items
#         ]
#     }


# @router.get("/item/{item_id}", response_model=ItemGet)
# def get_item(item_id: int, session: SessionDep):
#     item = get_by_id(item_id, session)
#     if not item:
#         raise HTTPException(404, detail="User not found")
#     return item


# @router.post("/create_item")
# def create_item(item: UserCreate, session: SessionDep, response: Response):
#     item_id, name = create(item, session)
#     return {"success": True, "msg": f"Пользователь успешно создан. Добро пожаловать, {name}", "redirect": item_id}


# @router.patch("/update_item/{item_id}")
# def update_item(item_id: int, item_info: ItemUpdate, session: SessionDep):
#     return update(item_id, item_info, session)


# @router.delete("/delete_item/{item_id}")
# def delete_item(item_id: int, session: SessionDep):
#     return delete(item_id, session)
