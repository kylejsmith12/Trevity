from fastapi import APIRouter
from sqlmodel import Session, select
from models.menu_items import MenuItem
from db import engine

router = APIRouter()

@router.get("/menu_items/")
def get_menu_items():
    with Session(engine) as session:
        items = session.exec(select(MenuItem)).all()
        return items

@router.get("/menu_items/{item_id}")
def get_menu_item(item_id: int):
    with Session(engine) as session:
        item = session.get(MenuItem, item_id)
        if item:
            return item
        return {"error": "Item not found"}
