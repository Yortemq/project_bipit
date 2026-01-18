from fastapi import APIRouter

from app.core.database import SessionDep, create_tables
from app.domains.auth.models import User
from app.domains.auth.service import _get_password_hash

router = APIRouter()


@router.post("/drop_and_create_tables_db")
def drop_and_create_all_tables():
    create_tables()
    return True


@router.post("/fill_the_db")
def fill_the_db(session: SessionDep):
    new_user = User(
        username="admin",
        email="admin@mail.com",
        role="admin",
        full_name="Администратор",
        password=_get_password_hash("admin"),
    )
    new_user2 = User(
        username="user_1",
        email="user@mail.com",
        role="user",
        full_name="Пользователь 1",
        password=_get_password_hash("qwerty"),
    )
    new_user3 = User(
        username="user_2",
        email="u@mail.com",
        role="user",
        full_name="Пользователь 2",
        password=_get_password_hash("user"),
    )
    session.add(new_user)
    session.add(new_user2)
    session.add(new_user3)
    session.commit()
    return True
