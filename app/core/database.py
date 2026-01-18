from typing import Annotated

from fastapi import Depends
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.base_model import Base
from app.core.config import settings
from app.core.logger import logger

engine = create_engine(url=settings.DATABASE_URL_psycopg, echo=True) #, pool_size=5, max_overflow=10)
engine.echo = True
local_session = sessionmaker(engine)


def create_tables():
    engine.echo = False
    Base.metadata.drop_all(engine)
    logger.info("Таблицы удалены")
    Base.metadata.create_all(engine)
    logger.info("Таблицы созданы")
    engine.echo = True


def get_local_session():
    with local_session() as session:
        yield session

SessionDep = Annotated[Session, Depends(get_local_session)]
