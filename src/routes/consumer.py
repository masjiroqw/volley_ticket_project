from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories.subscription_repo import SubscriptionRepo
from deps import get_current_user, get_session
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.show_match_schema import MatchSchema
from src.schema.user_schema import UserSchema
from src.services.consumer_service import ConsumerService, Status

consumer_router = APIRouter()

@consumer_router.get("/all_matches")
async def show_all_matches(user:User = Depends(get_current_user), 
                           s:AsyncSession=Depends(get_session)):
    service = ConsumerService()
    consumer_data = await service.show_all_matches(user=user, s=s)
    if consumer_data == Status.MATCH_IS_NOT_FOUND:
        raise HTTPException(status_code=404, detail="not found")
    return consumer_data

@consumer_router.get("/match")
async def show_match(match_id:int, 
                     user:User = Depends(get_current_user),
                     s:AsyncSession=Depends(get_session)):
    service = ConsumerService()
    match = await service.show_match(user=user, match_id=match_id,s=s)
    if match == Status.MATCH_IS_NOT_FOUND:
        raise HTTPException(status_code=404, detail="not found")
    return match

@consumer_router.get("/personal_account")
async def show_personal_account(user:User=Depends(get_current_user),
                                s:AsyncSession=Depends(get_session)):
    service = ConsumerService()
    return await service.show_personal_account(user=user,s=s)

@consumer_router.post("/top_up_balance")
async def top_up_balance(balance:int, user:User=Depends(get_current_user),
                         s:AsyncSession=Depends(get_session)):
    service = ConsumerService()
    return await service.top_up_balance(user=user, balance=balance,s=s)

@consumer_router.post("/buy_premium")
async def buy_premium(user:User=Depends(get_current_user),
                      s:AsyncSession=Depends(get_session)):
    service = ConsumerService()
    return await service.buy_premium(user=user,s=s)

@consumer_router.post("/buy_ticket")
async def buy_ticket(match_id:int, 
                     user:User=Depends(get_current_user), 
                     s:AsyncSession=Depends(get_session)):
    service = ConsumerService()
    await service.buy_ticket(s=s,user=user,match_id=match_id)