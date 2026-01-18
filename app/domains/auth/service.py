from collections.abc import Sequence

from fastapi import Depends, HTTPException, status
from passlib.hash import bcrypt
from sqlalchemy import select

from app.core.config import settings
from app.core.database import SessionDep
from app.core.security import get_info_from_request, get_info_from_request_for_root
from app.domains.auth.models import User, UserCreate, UserGet, UserGetWithRole, UserId, UserLogin, UserUpdate


def get_by_id(id: UserId, session) -> UserGet | None:
    """Получает пользователя по id"""
    return session.query(User).filter(User.user_id == id).one_or_none()


def get_all(session) -> Sequence[User]:
    """Получает последовательность всех пользователей"""
    return session.query(User)


def create(user: UserCreate, session) -> tuple[UserId, str]:
    """Создает нового пользователя"""
    user.password = _get_password_hash(user.password)
    new_user = User(**user.model_dump())
    session.add(new_user)
    session.flush()
    user_id, username = new_user.user_id, new_user.username
    session.commit()
    return user_id, username


def update(user_id: UserId, new_user_info: UserUpdate, session) -> UserId | None:
    """Обновляет пользователя"""
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(404, detail="User not found")
    if new_user_info.password and new_user_info.new_password:
        if not _is_password_valid(user_id, new_user_info.password, session):
            raise HTTPException(400, detail="Incorrect password")
        new_user_info.password = _get_password_hash(new_user_info.new_password)

    for key, value in new_user_info:
        if value:
            setattr(user, key, value)
    session.commit()
    return user_id


def delete(user_id: UserId, session) -> UserId:
    """Удаляет пользователя из хранилища"""
    user = session.get(User, user_id)

    if not user:
        raise HTTPException(404, detail="User not found")

    session.delete(user)
    session.commit()
    return user_id


def login(session, user_in: UserLogin) -> UserId | None:
    user = _get_by_email(user_in.login, session)
    if not user:
        raise HTTPException(404, detail="User not found")

    if _is_password_valid(user.user_id, user_in.password, session):
        return user.user_id

    return None


def get_user_from_token_for_root(
    session: SessionDep, current_id: UserId = Depends(get_info_from_request_for_root)
) -> UserGet | None:
    """Получаем текущего пользователя из токена"""

    user = get_by_id(current_id, session)
    return UserGetWithRole.model_validate(user) if user else None


def get_current_user_from_token(
    session: SessionDep, current_id: UserId = Depends(get_info_from_request)
) -> UserGet | None:
    """Получаем текущего пользователя из токена"""

    user = get_by_id(current_id, session)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return UserGetWithRole.model_validate(user)


def upgrade_to_premium(session, user_id: UserId):
    user = get_by_id(user_id, session)
    user.role = "premium"
    session.commit()
    return True


def _is_password_valid(user_id: UserId, incoming_password, session) -> bool:
    current_password = _get_password_hash_from_db(user_id, session)
    return current_password == _get_password_hash(incoming_password)


def _get_by_email(user_email: str, session) -> User | None:
    """Получает пользователя по id"""
    return session.query(User).filter(User.email == user_email).one_or_none()


def _get_password_hash(incoming_password: str) -> str:
    """Получает хэш пароля по id пользователя"""
    return bcrypt.using(salt=settings.PASSWORD_SALT).hash(incoming_password)


def _get_password_hash_from_db(user_id: UserId, session) -> str:
    """Получает хэш пароля по id пользователя"""
    return session.scalar(select(User.password).where(User.user_id == user_id))
