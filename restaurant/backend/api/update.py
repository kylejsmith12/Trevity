from fastapi import APIRouter
from sqlmodel import Session
from models.menu_items import MenuItem
from db import engine

router = APIRouter()

@router.put("/menu_items/{item_id}")
def update_menu_item(item_id: int, updated: MenuItem):
    with Session(engine) as session:
        item = session.get(MenuItem, item_id)
        if not item:
            return {"error": "Item not found"}
        item.name = updated.name
        item.category = updated.category
        session.add(item)
        session.commit()
        session.refresh(item)
        return item
