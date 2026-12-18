
import os

from fastapi import APIRouter, Depends, HTTPException

from deps import get_current_user
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.subscription_repo import SubscriptionRepo
from src.database.repositories.user_repo import UserRepo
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

@admin_router.post("/set_sub_price")
async def set_sub_price(price:int,user:User = Depends(get_current_user)): 
    if user.id != int(os.environ["ADMIN_ID"]):
        raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = SubscriptionRepo(s)
        await repo.create_sub_data(price=price)
        return {"action": "success"}

@admin_router.post("/ban_user")
async def ban_user(id_for_ban:int,user:User = Depends(get_current_user)):
    if user.id != int(os.environ["ADMIN_ID"]):
        raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = UserRepo(s)
        user_data = await repo.find_user_by_id(user_id=id_for_ban, with_tickets=False)
        if user_data:
            user_data.is_banned = True
            await s.commit()
        
        