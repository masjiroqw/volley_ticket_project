from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories.subscription_repo import SubscriptionRepo
from deps import get_current_user, get_session, get_uow
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.show_match_schema import MatchSchema
from src.schema.user_schema import UserSchema
from src.services.consumer_service import ConsumerService
from src.database.unitofwork.uow import UOW
from exceptions import InsufficientFundsError, ItemIsOutOfStockError,MatchIsNotFoundError
consumer_router = APIRouter()
@consumer_router.get("/all_matches")
async def show_all_matches(user:User = Depends(get_current_user), 
                           uow:UOW=Depends(get_uow)):
    service = ConsumerService()
    try:
        return await service.show_all_matches(user=user, uow=uow)
    except MatchIsNotFoundError:
        raise HTTPException(status_code=404, detail="not found")
        

@consumer_router.get("/match")
async def show_match(match_id:int, 
                     user:User = Depends(get_current_user),
                     uow:UOW=Depends(get_uow)):
    service = ConsumerService()
    try:
        return await service.show_match(user=user, match_id=match_id,uow=uow)
    except MatchIsNotFoundError:
        raise HTTPException(status_code=404, detail="not found")
    
    

@consumer_router.get("/personal_account")
async def show_personal_account(user:User=Depends(get_current_user),
                                uow:UOW=Depends(get_uow)):
    service = ConsumerService()
    return await service.show_personal_account(user=user,uow=uow)

@consumer_router.post("/top_up_balance")
async def top_up_balance(balance:int, user:User=Depends(get_current_user),
                         uow:UOW=Depends(get_uow))):
    service = ConsumerService()
    return await service.top_up_balance(user=user, balance=balance, uow=uow)

@consumer_router.post("/buy_premium")
async def buy_premium(user:User=Depends(get_current_user),
                      uow:UOW=Depends(get_uow)):
    service = ConsumerService()
    return await service.buy_premium(user=user, uow=uow)

@consumer_router.post("/buy_ticket")
async def buy_ticket(match_id:int, 
                     user:User=Depends(get_current_user),
                     uow:UOW=Depends(get_uow)):
    service = ConsumerService()
    try:
        await service.buy_ticket(user=user,match_id=match_id, uow=uow)
    except MatchIsNotFoundError:
        raise HTTPException(status_code=404, detail="not found")
    except InsufficientFundsError:
        raise HTTPException(status_code=400, detail="bad request")
    except ItemIsOutOfStockError:
        raise HTTPException(status_code=400, detail="bad request")
        
    