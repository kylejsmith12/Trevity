from typing import Optional
from sqlmodel import SQLModel, Field

class MenuItem(SQLModel, table=True):
    __table_args__ = {"schema": "menu_schema"}
    id: Optional[int] = Field(default=None, primary_key=True)
    category: str
    name: str
