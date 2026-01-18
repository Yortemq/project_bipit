from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse, RedirectResponse


def unauthorized_handler(request: Request, exc: HTTPException):
    """
    Обработчик для 401 Unauthorized.
    - Для браузеров (HTML-запросов) — редирект на /auth/login
    - Для API (JSON-запросов) — стандартный 401 JSON
    """
    accept_header = request.headers.get("accept", "")

    if "text/html" in accept_header.lower():
        next_url = str(request.url)
        login_url = f"/auth/login?next={next_url}" if next_url != "http://127.0.0.1:8000/" else "/auth/login"
        return RedirectResponse(url=login_url, status_code=303)

    return JSONResponse(
        status_code=401,
        content={"detail": "Unauthorized"},
        headers={"WWW-Authenticate": "Bearer"}
    )
