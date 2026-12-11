from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from deps import get_current_user, get_session
from exceptions import InsufficientFundsError
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.user_repo import UserRepo

consumer_router = APIRouter()

@consumer_router.get("/all_matches")
async def show_all_matches(user:User = Depends(get_current_user)):
    async with session() as s:
        repo = MatchRepo(s)
        matches = await repo.show_matches()
        if matches is None:
            raise HTTPException(status_code=404, detail="not found")
        available_matches = [match.id for match in matches]
        return {"available_matches": available_matches, "user_id": user.id}

@consumer_router.get("/match")
async def show_match(match_id:int, user:User = Depends(get_current_user)):
    async with session() as s:
        repo = MatchRepo(s)
        result = await repo.show_match(match_id)
        return {"match_data": result, "user": user}


@consumer_router.get("/personal_account")
async def show_personal_account(user:User=Depends(get_current_user)):
    return {"user_data": user}
  

@consumer_router.post("/buy_ticket")
async def buy_ticket(match_id:int, 
                     user:User=Depends(get_current_user), 
                     s:AsyncSession=Depends(get_session)):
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
        
        user_data.balance =- match.tickets_price
        match.tickets_quantity =- 1
        if match.tickets_quantity <= 0:
            match.is_available = False
            await s.commit()
        await ticket_repo.create_ticket(ticket_price=match.tickets_price, match=match, user=user_data)
        await s.commit()