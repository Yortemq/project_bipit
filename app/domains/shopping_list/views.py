from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.database import SessionDep
from app.core.logger import logger  # noqa: F401
from app.core.security import PermissionChecker
from app.domains.auth.models import UserEmail, UserGetWithRole
from app.domains.auth.service import get_current_user_from_token
from app.domains.shopping_list.models import CreateList, GetFullListInfo, GetGeneralInfoList, UpdateList
from app.domains.shopping_list.service import (
    add_list_and_user,
    create,
    delete,
    get_all,
    get_all_shared_lists,
    get_by_id,
    remove_user_from_shopping_list,
    share_list_for_user,
    update,
)

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()


@router.get("/prob")
def prob(session: SessionDep):
    add_list_and_user(session)
    return True


@router.post("/{list_id}/share")
def share_list(session: SessionDep, list_id: int, user_email: UserEmail):
    user_id, username = share_list_for_user(session, list_id, user_email)
    return {"success": True, "user_id": user_id, "username": username}


@router.delete("/{list_id}/share/{user_id}")
def remove_in_shopping_list(session: SessionDep, list_id: int, user_id: int):
    suc = remove_user_from_shopping_list(session, list_id, user_id)
    return {"success": suc}


@router.post("/create_list", name="create_list")
@PermissionChecker(["user", "premium"])
def create_new_list(
    session: SessionDep, new_list: CreateList, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    create(session, new_list, current_user.user_id)
    return RedirectResponse(url="/lists", status_code=303)


@router.get("/create_list", name="create_list")
def create_list_get(request: Request, current_user: UserGetWithRole = Depends(get_current_user_from_token)):
    return templates.TemplateResponse("create_list.html", {"request": request, "current_user": current_user})


@router.get("/{list_id}", name="get_list", response_model=GetFullListInfo)  # , response_class=HTMLResponse)
@PermissionChecker(["user", "premium"])
def get_list(
    session: SessionDep,
    list_id: int,
    request: Request,
    current_user: UserGetWithRole = Depends(get_current_user_from_token),
):
    shopping_list = get_by_id(session, list_id, current_user.user_id)
    if not shopping_list:
        raise HTTPException(404, "list_not_found")
    return templates.TemplateResponse(
        "list_detail.html",
        {"request": request, "shopping_list": shopping_list, "current_user": current_user, "list_id": list_id},
    )


# TODO привести все к 1 порядку
# TODO добавить прогресс и дату
@router.get("/", name="shopping_lists", response_model=list[GetGeneralInfoList])  # , response_class=HTMLResponse)
@PermissionChecker(["user", "premium"])
def get_all_user_lists(
    session: SessionDep, request: Request, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    shopping_lists = get_all(session, current_user.user_id)
    # logger_list = [GetGeneralInfoList.model_validate(sh_l) for sh_l in shopping_lists]
    # logger.info(logger_list)
    shared_lists = get_all_shared_lists(session, current_user.user_id)
    return templates.TemplateResponse(
        "shopping_lists.html",
        {
            "request": request,
            "shopping_lists": shopping_lists,
            "shared_lists": shared_lists,
            "current_user": current_user,
        },
    )


@router.patch("/{list_id}")  # , response_class=HTMLResponse)
@PermissionChecker(["user", "premium"])
def update_list(
    session: SessionDep,
    list_id: int,
    new_list: UpdateList,
    current_user: UserGetWithRole = Depends(get_current_user_from_token),
):  # request: Request,
    update(session, list_id, new_list, current_user.user_id)
    # return templates.TemplateResponse("index.html", {"request": request, "shopping_lists": shopping_lists})
    # return shopping_lists


@router.delete("/{list_id}", name="delete_list")  # , response_class=HTMLResponse)
@PermissionChecker(["user", "premium"])
def delete_list(
    session: SessionDep, list_id: int, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):  # request: Request,
    delete(session, list_id, current_user.user_id)
    # return templates.TemplateResponse("index.html", {"request": request, "shopping_lists": shopping_lists})
    # return shopping_lists
