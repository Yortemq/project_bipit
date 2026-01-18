from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.core.database import SessionDep
from app.core.security import PermissionChecker, create_jwt_token
from app.domains.auth.models import UserCreate, UserGet, UserGetWithRole, UserLogin, UserUpdate
from app.domains.auth.service import (
    create,
    delete,
    get_all,
    get_by_id,
    get_current_user_from_token,
    login,
    update,
    upgrade_to_premium
)

templates = Jinja2Templates(directory="app/templates")

user_router = APIRouter()
auth_router = APIRouter()


@auth_router.get("/login", name="login", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})


@auth_router.post("/login")
def login_user(user_in: UserLogin, session: SessionDep, response: Response):
    """Маршрут для аутентификации"""
    if user_id := login(session, user_in):
        # Генерируем JWT-токен для пользователя
        token = create_jwt_token({"sub": str(user_id)})
        response.set_cookie(
            settings.JWT_ACCESS_COOKIE_NAME, token, expires=settings.ACCESS_TOKEN_EXPIRE_SECONDS, httponly=True
        )
        return {"access_token": token, "token_type": "bearer"}
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверные учетные данные")


@auth_router.get("/logout", name="logout")
def logout_user():
    response = RedirectResponse("/", status_code=303)
    response.delete_cookie(settings.JWT_ACCESS_COOKIE_NAME)
    return response


@user_router.get("/about_me", response_class=HTMLResponse)
def about_me(
    request: Request, session: SessionDep, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    """Информация о текущем пользователе"""
    return templates.TemplateResponse("profile.html", {"request": request, "current_user": current_user})


@auth_router.get("/register", name="register", response_class=HTMLResponse)
def register_get(request: Request):
    return templates.TemplateResponse("register.html", {"request": request})


@user_router.post("/upgrade_to_prem/{user_id}")
@PermissionChecker(["admin"])
def upgrade_user_to_prem(user_id: int, session: SessionDep, current_user: UserGetWithRole = Depends(get_current_user_from_token)):
    """Маршрут для администраторов"""
    upgrade_to_premium(session, user_id)
    return {"success": True}


@user_router.get("/", response_model=list[UserGet])
@PermissionChecker(["admin"])
def get_all_users(
    session: SessionDep, request: Request, current_user: UserGetWithRole = Depends(get_current_user_from_token)
):
    users = get_all(session)
    if not users:
        raise HTTPException(404, detail="Users not found")
    return templates.TemplateResponse(
        "admin_users.html",
        {
            "request": request,
            "users": [
                {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email,
                    "full_name": user.full_name,
                    "created_at": user.created_at,
                    "role": user.role,
                }
                for user in users
            ],
            "current_user": current_user,
        },
    )


@user_router.get("/{user_id}", response_model=UserGet)
def get_user(user_id: int, session: SessionDep):
    user = get_by_id(user_id, session)
    if not user:
        raise HTTPException(404, detail="User not found")
    return user


@user_router.post("/create_user")
def create_user(user: UserCreate, session: SessionDep, response: Response):
    user_id, username = create(user, session)
    token = create_jwt_token({"sub": str(user_id)})
    response.set_cookie(
        settings.JWT_ACCESS_COOKIE_NAME, token, expires=settings.ACCESS_TOKEN_EXPIRE_SECONDS, httponly=True
    )
    return {"success": True, "msg": f"Пользователь успешно создан. Добро пожаловать, {username}", "redirect": user_id}


@user_router.patch("/{user_id}")
def update_user(user_id: int, user_info: UserUpdate, session: SessionDep):
    return update(user_id, user_info, session)


@user_router.delete("/delete_user/{user_id}")
def delete_user(user_id: int, session: SessionDep):
    return delete(user_id, session)
