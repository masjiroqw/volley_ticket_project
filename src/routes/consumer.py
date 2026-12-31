from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from deps import get_current_user, get_session
from exceptions import (
    InsufficientFundsError,
    ItemIsOutOfStockError,
    MatchIsNotFoundError,
)
from src.database.models import User
from src.services.consumer_service import ConsumerService

consumer_router = APIRouter()
@consumer_router.get("/all_matches")
async def show_all_matches(user:User = Depends(get_current_user), 
                           session:AsyncSession=Depends(get_session)):
    service = ConsumerService(session)
    try:
        return await service.show_all_matches(user=user)
    except MatchIsNotFoundError:
        raise HTTPException(status_code=404, detail="not found")
        

@consumer_router.get("/match")
async def show_match(match_id:int, 
                     user:User = Depends(get_current_user),
                     session:AsyncSession=Depends(get_session)):
    service = ConsumerService(session)
    try:
        return await service.show_match(user=user, match_id=match_id)
    except MatchIsNotFoundError:
        raise HTTPException(status_code=404, detail="not found")
    
    

@consumer_router.get("/personal_account")
async def show_personal_account(user:User=Depends(get_current_user),
                                session:AsyncSession=Depends(get_session)):
    service = ConsumerService(session)
    return await service.show_personal_account(user=user)

@consumer_router.post("/top_up_balance")
async def top_up_balance(balance:int, user:User=Depends(get_current_user),
                         session:AsyncSession=Depends(get_session)):
    service = ConsumerService(session)
    return await service.top_up_balance(user=user, balance=balance)

@consumer_router.post("/buy_premium")
async def buy_premium(user:User=Depends(get_current_user),
                      session:AsyncSession=Depends(get_session)):
    service = ConsumerService(session)
    try:
        return await service.buy_premium(user=user)
    except InsufficientFundsError:
        raise HTTPException(status_code=400, detail="bad request")

@consumer_router.post("/buy_ticket")
async def buy_ticket(match_id:int, 
                     user:User=Depends(get_current_user),
                     session:AsyncSession=Depends(get_session)):
    service = ConsumerService(session)
    try:
        return await service.buy_ticket(user=user, match_id=match_id)
    except MatchIsNotFoundError:
        raise HTTPException(status_code=404, detail="not found")
    except InsufficientFundsError:
        raise HTTPException(status_code=400, detail="bad request")
    except ItemIsOutOfStockError:
        raise HTTPException(status_code=400, detail="bad request")
