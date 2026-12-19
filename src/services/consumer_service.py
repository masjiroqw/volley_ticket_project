from enum import Enum


from sqlalchemy.ext.asyncio import AsyncSession
from exceptions import MatchIsNotFoundError, InsufficientFundsError,ItemIsOutOfStockError
from database.repositories.subscription_repo import SubscriptionRepo
from deps import get_current_user, get_session
from src.database.db import session
from src.database.models import Match, User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.show_match_schema import MatchSchema
from src.schema.user_schema import UserSchema
from src.database.unitofwork.uow import UOW


def _sync_match_availability(match:Match) -> bool:
    if match.tickets_quantity <= 0:
        match.is_available = False
        return False
    return True

      
class ConsumerService:  
        
    async def show_all_matches(self, user:User, uow:UOW) -> dict|Enum:
            matches = await uow.match_repo.show_matches()
            if matches is None:
                raise MatchIsNotFoundError
            available_matches = [match.id for match in matches]
            return {"available_matches": available_matches, "user_id": user.id}
        
    async def show_match(self, user:User, match_id:int, uow:UOW):
            result = await uow.match_repo.show_match(match_id)
            if result is None:
                raise MatchIsNotFoundError
            return {"match_data": MatchSchema(match_name=result.name,
                                                description=result.description,
                                                tickets_quantity=result.tickets_quantity,
                                                tickets_price=result.tickets_price), "user_id": user.id}
    async def show_personal_account(self, user:User, uow:UOW):
            user_data = await uow.user_repo.find_user_by_id(user_id=user.id, with_tickets=True)
            return UserSchema(tickets=user_data.tickets,
                                  id=user_data.id,
                                  is_premium=user_data.is_premium,
                                  is_banned=user_data.is_banned,
                                  balance=user_data.balance)
    async def top_up_balance(self, user:User, balance:int, uow:UOW):
            await uow.user_repo.top_up_balance(balance=balance, user_id=user.id)
            await uow.commit()
            return {"action": "success"}
        
    async def buy_premium(self, user:User,uow:UOW):
            sub = await uow.sub_repo.find_subscription()
            user_data = await uow.user_repo.find_user_by_id(user_id=user.id)
            if user_data:
                user_data.balance -= sub.subscription_price
                user_data.is_premium = True
                await uow.commit()
                return {"action":"success"}
            
    async def buy_ticket(self, user:User, match_id:int, uow:UOW):
        user_data = await uow.user_repo.find_user_by_id(user.id) 
        match = await uow.match_repo.show_match(match_id)
        if match is None:
            raise MatchIsNotFoundError
        if not _sync_match_availability:
            await uow.commit()
            raise ItemIsOutOfStockError 
        if user_data.is_premium is True:
            price = int(match.tickets_price * 0.8)
        else:
            price = match.tickets_price       
        if user_data.balance < price:
            raise InsufficientFundsError
        user_data.balance -= price
        match.tickets_quantity -= 1
        if not _sync_match_availability:
            await uow.ticket_repo.create_ticket(ticket_price=price, match=match, user=user_data)
            await uow.commit()
            return {"action":"ticket purchased"}