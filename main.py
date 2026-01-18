import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.exception_handler import unauthorized_handler
from app.api.router import common_router

app = FastAPI()

app.add_exception_handler(401, unauthorized_handler)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")
app.include_router(router=common_router)


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
