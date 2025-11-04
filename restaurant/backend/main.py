from fastapi import FastAPI
from sqlmodel import SQLModel
from api import create, read, update, delete
from db import engine  

app = FastAPI(title="Restaurant Menu API")

app.include_router(create.router)
app.include_router(read.router)
app.include_router(update.router)
app.include_router(delete.router)

@app.on_event("startup")
def on_startup():
    SQLModel.metadata.create_all(engine)
