from fastapi import HTTPException

from app.domains.list_category.models import Category


def get_all(session):
    return session.query(Category)


def create(session, category):
    new_category = Category(**category.model_dump())
    session.add(new_category)
    session.flush()
    category_id, name = new_category.category_id, new_category.name
    session.commit()
    return category_id, name


def update(session, category_id: int, new_category):
    category = session.get(Category, category_id)

    if not category:
        raise HTTPException(404, "Category not found")

    for key, value in new_category:
        setattr(category, key, value)

    session.commit()
    return category_id


def delete(session, category_id: int):
    category = session.get(Category, category_id)

    if not category:
        raise HTTPException(404, "Category not found")

    session.delete(category)
    session.commit()
    return {"message": "Category was removed"}
