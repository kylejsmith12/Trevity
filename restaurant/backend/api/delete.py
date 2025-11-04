from fastapi import APIRouter
from sqlmodel import Session
from models.menu_items import MenuItem
from db import engine

router = APIRouter()

@router.delete("/menu_items/{item_id}")
def delete_menu_item(item_id: int):
    with Session(engine) as session:
        item = session.get(MenuItem, item_id)
        if not item:
            return {"error": "Item not found"}
        session.delete(item)
        session.commit()
        return {"success": True}
