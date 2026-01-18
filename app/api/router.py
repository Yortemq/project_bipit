from fastapi import APIRouter

from app.api.prepare_database import router as prepare_router
from app.api.root_router import router as root_router
from app.domains.auth.views import auth_router, user_router
from app.domains.item.views import router as item_router
from app.domains.list_category.views import router as list_category_router
from app.domains.shopping_list.views import router as list_router

common_router = APIRouter()

common_router.include_router(router=user_router, prefix="/users", tags=["Users"])
common_router.include_router(router=auth_router, prefix="/auth", tags=["Authenticate"])
common_router.include_router(router=item_router, prefix="/items", tags=["Items"])
common_router.include_router(router=list_router, prefix="/lists", tags=["Lists"])
common_router.include_router(router=prepare_router, prefix="/prepare", tags=["Preparation"])
common_router.include_router(router=list_category_router, prefix="/item_category", tags=["Item category"])
common_router.include_router(router=root_router, tags=["Root"])
