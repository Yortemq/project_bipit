import datetime
from functools import wraps

import jwt
from fastapi import HTTPException, Request, status

from app.core.config import settings


def create_jwt_token(data: dict):
    """Создает JWT-токен с указанием времени истечения"""
    to_encode = data.copy()
    expire = datetime.datetime.utcnow() + datetime.timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_SECONDS)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def get_info_from_request(request: Request):
    """Получаем информацию о пользователе из токена"""
    token = request.cookies.get(settings.JWT_ACCESS_COOKIE_NAME)

    """Получаем информацию о пользователе из токена"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return int(payload.get("sub"))
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Токен устарел")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Ошибка авторизации")

def get_info_from_request_for_root(request: Request):
    """Получаем информацию о пользователе из токена"""
    token = request.cookies.get(settings.JWT_ACCESS_COOKIE_NAME)

    """Получаем информацию о пользователе из токена"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return int(payload.get("sub"))
    except Exception:
       return None

class PermissionChecker:
    """Декоратор для проверки ролей пользователя"""

    def __init__(self, roles: list[str]):
        self.roles = roles

    def __call__(self, func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            user = kwargs.get("current_user")
            if not user:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Требуется аутентификация")

            if "admin" in user.role:
                return func(*args, **kwargs)

            # if not any(role in user.roles for role in self.roles):
            #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав для доступа")
            if user.role not in self.roles:
                raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Недостаточно прав для доступа")
            return func(*args, **kwargs)

        return wrapper
