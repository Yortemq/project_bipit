from datetime import datetime
from typing import Annotated

from sqlalchemy import text
from sqlalchemy.orm import DeclarativeBase, mapped_column


# TODO
class Base(DeclarativeBase):
    pass
    # type_annotation_map = {

    # }


intpk = Annotated[int, mapped_column(primary_key=True)]
created_at = Annotated[datetime, mapped_column(server_default=text("timezone('utc', now())"))]
