from fastapi import HTTPException
from sqlalchemy import not_, or_
from sqlalchemy.orm import joinedload

from app.domains.auth.models import User, UserEmail, UserId
from app.domains.item.models import Item
from app.domains.shopping_list.models import CreateList, ShoppingList, ShoppingListsToUsers, UpdateList


def get_all(session, user_id: UserId):
    return session.query(ShoppingList).where(ShoppingList.user_id == user_id).where(ShoppingList.user_id == user_id)


def get_by_id(session, list_id: int, user_id: UserId):
    shopping_list = (
        session.query(ShoppingList)
        .filter(
            or_(
                ShoppingList.user_id == user_id,
                ShoppingList.users.any(User.user_id == user_id),
            )
        )
        .filter(ShoppingList.list_id == list_id)
        .options(
            joinedload(ShoppingList.items),
            joinedload(ShoppingList.users),
        )
        .one_or_none()
    )
    if not shopping_list:
        raise HTTPException(404, "List not found")
    return shopping_list


def create(session, input_list: CreateList, user_id: UserId):
    list_of_items = [Item(**item.model_dump()) for item in input_list.items]
    new_list = ShoppingList(**input_list.model_dump())
    new_list.user_id = user_id
    new_list.items = list_of_items
    session.add(new_list)
    session.commit()


def update(session, list_id: int, new_list: UpdateList, user_id: UserId):
    shopping_list = (
        session.query(ShoppingList)
        .filter(
            or_(
                ShoppingList.user_id == user_id,
                ShoppingList.users.any(User.user_id == user_id),
            )
        )
        .filter(ShoppingList.list_id == list_id)
        .one_or_none()
    )

    if not shopping_list:
        raise HTTPException(404, "List not found")

    for key, value in new_list:
        if value:
            setattr(shopping_list, key, value)

    session.commit()
    return list_id


def delete(session, list_id: int, user_id: UserId):
    shopping_list = (
        session.query(ShoppingList)
        .filter(
            or_(
                ShoppingList.user_id == user_id,
                ShoppingList.users.any(User.user_id == user_id),
            )
        )
        .filter(ShoppingList.list_id == list_id)
        .one_or_none()
    )

    if not shopping_list:
        raise HTTPException(404, "List not found")

    session.delete(shopping_list)
    session.commit()
    return {"message": "Item was removed"}


def share_list_for_user(session, list_id: int, user_email: UserEmail):
    current_list = session.get(ShoppingList, list_id)
    user = session.query(User).filter(User.email == user_email.email).one_or_none()
    if user is not None:
        current_list.users.append(user)
        user_id = user.user_id
        username = user.username
        session.commit()
        return user_id, username
    raise HTTPException(404, "User not found")


def remove_user_from_shopping_list(session, list_id: int, user_id: UserId):
    result = (
        session.query(ShoppingListsToUsers)
        .filter(ShoppingListsToUsers.shopping_list_id == list_id, ShoppingListsToUsers.user_id == user_id)
        .delete()
    )

    session.commit()

    return result > 0


def add_list_and_user(session):
    new_list = ShoppingList(title="Prob list 1 owner 1", user_id=1)
    user1 = session.get(User, 1)
    user2 = session.get(User, 2)
    user3 = session.get(User, 3)
    new_list.users.append(user2)
    new_list.users.append(user3)
    session.add(new_list)

    new_list2 = ShoppingList(title="Prob owner 2", user_id=2)
    new_list2.users.append(user1)
    new_list2.users.append(user3)
    session.add(new_list2)

    new_list3 = ShoppingList(title="Prob list 2 owner 1", user_id=1)
    new_list3.users.append(user2)
    new_list3.users.append(user3)
    session.add(new_list3)

    session.commit()

    # Теперь добавляем товары в каждый список
    # Список 1 (owner 1)
    items_list1 = [
        Item(name="Молоко 3.2%", count=2, price=85, list=new_list),
        Item(name="Хлеб белый", count=1, price=45, list=new_list),
        Item(name="Яйца куриные", count=10, price=120, list=new_list),
        Item(name="Масло сливочное", count=1, price=220, list=new_list),
    ]

    # Список 2 (owner 2)
    items_list2 = [
        Item(name="Курица целая", count=1, price=350, list=new_list2),
        Item(name="Картофель", count=5, price=35, list=new_list2),
        Item(name="Морковь", count=3, price=25, list=new_list2),
    ]

    # Список 3 (owner 1, второй список)
    items_list3 = [
        Item(name="Сметана 20%", count=2, price=90, list=new_list3),
        Item(name="Сыр твердый", count=1, price=480, list=new_list3),
        Item(name="Колбаса Докторская", count=1, price=450, list=new_list3),
        Item(name="Огурцы свежие", count=5, price=150, list=new_list3),
    ]

    # Добавляем все товары
    for item in items_list1 + items_list2 + items_list3:
        session.add(item)

    # Финальный коммит
    session.commit()
    return True


def get_all_shared_lists(session, user_id: UserId):
    query = (
        session.query(
            ShoppingList,
            User.username.label("owner_username"),  # ← username ВЛАДЕЛЬЦА списка
        )
        .join(User, ShoppingList.user_id == User.user_id)  # ← join с User по owner_id
        .join(ShoppingListsToUsers, ShoppingList.list_id == ShoppingListsToUsers.shopping_list_id)
        .filter(ShoppingListsToUsers.user_id == user_id)  # ← текущий пользователь в shared
        .filter(not_(ShoppingList.user_id == user_id))  # ← он не владелец
    )

    result = session.execute(query)
    return result.scalars().all()
