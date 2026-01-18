from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from app.domains.auth.models import UserGetWithRole
from app.domains.auth.service import get_user_from_token_for_root

templates = Jinja2Templates(directory="app/templates")

router = APIRouter()


@router.get("/", name="root",  response_class=HTMLResponse)
def root(request: Request,  current_user: UserGetWithRole = Depends(get_user_from_token_for_root)):
    if current_user:
        return RedirectResponse(url="/lists", status_code=303)
    else:
        return templates.TemplateResponse("index.html", {"request": request})
