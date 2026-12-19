
import os
from src.services.admin_service import AdminService
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from deps import get_current_user, get_session, get_current_admin
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.subscription_repo import SubscriptionRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.create_match_schema import CreateMatchSchema

admin_router = APIRouter()



@admin_router.post("/create_match")
async def create_match(data:CreateMatchSchema, admin:User = Depends(get_current_admin), s:AsyncSession=Depends(get_session)) -> dict:
    service = AdminService()
    result = await service.create_match(data=data, s=s)
    return result
    

@admin_router.post("/set_sub_price")
async def set_sub_price(price:int,admin:User = Depends(get_current_admin))->dict:
    service = AdminService()
    return await service.set_sub_price(price=price)

@admin_router.post("/ban_user")
async def ban_user(id_for_ban:int,admin:User = Depends(get_current_admin)):
    service = AdminService()
    return await service.ban_user(id_for_ban=id_for_ban)
        
        