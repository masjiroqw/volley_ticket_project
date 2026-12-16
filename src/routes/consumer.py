from regex import R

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

consumer_router = APIRouter()

@consumer_router.get("/all_matches")
async def show_all_matches(user:User = Depends(get_current_user)):
    if user.is_banned is True:
        raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = MatchRepo(s)
        matches = await repo.show_matches()
        if matches is None:
            raise HTTPException(status_code=404, detail="not found")
        available_matches = [match.id for match in matches]
        return {"available_matches": available_matches, "user_id": user.id}

@consumer_router.get("/match")
async def show_match(match_id:int, user:User = Depends(get_current_user)):
    if user.is_banned is True:
        raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = MatchRepo(s)
        result = await repo.show_match(match_id)
        return {"match_data": MatchSchema(match_name=result.name,
                                          description=result.description,
                                          tickets_quantity=result.tickets_quantity,
                                          tickets_price=result.tickets_price), "user": user}


@consumer_router.get("/personal_account")
async def show_personal_account(user:User=Depends(get_current_user)):
    if user.is_banned is True:
            raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = UserRepo(s)
        user_data = await repo.find_user_by_id(user_id=user.id, with_tickets=True)
        return UserSchema(tickets=user_data.tickets,
                          id=user_data.id,
                          is_premium=user_data.is_premium,
                          is_banned=user_data.is_banned,
                          balance=user_data.balance)

@consumer_router.post("/top_up_balance")
async def top_up_balance(balance:int, user:User=Depends(get_current_user)):
    if user.is_banned is True:
            raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        repo = UserRepo(s)
        await repo.top_up_balance(balance=balance, user_id=user.id)
        await s.commit()
        return {"action": "success"}
@consumer_router.post("/buy_premium")
async def buy_premium(user:User=Depends(get_current_user)):
    if user.is_banned is True:
            raise HTTPException(status_code=403, detail="forbidden")
    async with session() as s:
        user_repo = UserRepo(s)
        sub_repo = SubscriptionRepo(s)
        sub = await sub_repo.find_subscription()
        user_data = await user_repo.find_user_by_id(user_id=user.id)
        if user_data:
            user_data.balance -= sub.subscription_price
            user_data.is_premium = True
            await s.commit()
@consumer_router.post("/buy_ticket")
async def buy_ticket(match_id:int, 
                     user:User=Depends(get_current_user), 
                     s:AsyncSession=Depends(get_session)):
        if user.is_banned is True:
            raise HTTPException(status_code=403, detail="forbidden")
        match_repo = MatchRepo(s)
        user_repo = UserRepo(s)
        ticket_repo = TicketRepo(s)
        user_data = await user_repo.find_user_by_id(user.id) 
        if user_data is None:
            raise HTTPException(status_code=404, detail="user is not found")
        match = await match_repo.show_match(match_id)
        if match is None:
            raise HTTPException(status_code=404, detail="match is not found")
        if match.tickets_quantity <= 0:
            match.is_available = False
            await s.commit()
            raise HTTPException(status_code=409, detail="item is out of stock")
        
        if user_data.balance < match.tickets_price:
            raise HTTPException(status_code=402, detail="insufficient funds")
        
        user_data.balance -= match.tickets_price
        match.tickets_quantity -= 1
        if match.tickets_quantity <= 0:
            match.is_available = False
            await s.commit()
        await ticket_repo.create_ticket(ticket_price=match.tickets_price, match=match, user=user_data)
        await s.commit()