from fastapi import FastAPI

from src.routes.admin import admin_router
from src.routes.auth import auth_router
from src.routes.consumer import consumer_router

app = FastAPI(title="Volleyball ticker API")

app.include_router(auth_router)
app.include_router(admin_router)
app.include_router(consumer_router)