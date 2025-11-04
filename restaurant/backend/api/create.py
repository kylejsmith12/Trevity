from fastapi import APIRouter
from sqlmodel import Session, select
from models.menu_items import MenuItem
from db import engine

router = APIRouter()

@router.post("/menu_items/")
def create_menu_item(item: MenuItem):
    with Session(engine) as session:
        session.add(item)
        session.commit()
        session.refresh(item)
        return item
