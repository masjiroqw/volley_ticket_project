
import os

from fastapi import APIRouter, Depends, HTTPException

from deps import get_current_user
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.schema.create_match_schema import CreateMatchSchema

admin_router = APIRouter()

@admin_router.post("/create_match")
async def create_match(data:CreateMatchSchema, user:User = Depends(get_current_user)):
    if user.id != int(os.environ["ADMIN_ID"]):
        raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = MatchRepo(s)
        await repo.create_match(name=data.name,
                          description=data.description,
                          target_time=data.target_time,
                          tickets_quantity=data.tickets_quantity,
                          tickets_price=data.tickets_price)
        return {"action": "success"}
    