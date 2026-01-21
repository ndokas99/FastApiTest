from fastapi import FastAPI

from routers.admin import admin_route
from routers.notes import notes_route
from database.database import create_db_and_tables
from routers.login import login_route


app = FastAPI()
app.include_router(login_route)
app.include_router(notes_route)
app.include_router(admin_route)


@app.on_event('startup')
def on_startup():
    create_db_and_tables()

