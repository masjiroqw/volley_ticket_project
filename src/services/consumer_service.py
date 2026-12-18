from enum import Enum


from sqlalchemy.ext.asyncio import AsyncSession

from database.repositories.subscription_repo import SubscriptionRepo
from deps import get_current_user, get_session
from src.database.db import session
from src.database.models import Match, User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.show_match_schema import MatchSchema
from src.schema.user_schema import UserSchema


class Status(Enum):
    MATCH_IS_NOT_FOUND = "match_is_not_found"
    ITEM_IS_OUT_OF_STOCK = "item_is_out_of_stock"
    INSUFFICIENT_FUNDS="insufficient_funds"

def _sync_match_availability(match:Match) -> bool:
    if match.tickets_quantity <= 0:
        match.is_available = False
        return False
    return True

      
class ConsumerService:
    async def show_all_matches(self, user:User, s:AsyncSession) -> dict|Enum:
            repo = MatchRepo(s)
            matches = await repo.show_matches()
            if matches is None:
                return Status.MATCH_IS_NOT_FOUND
            available_matches = [match.id for match in matches]
            return {"available_matches": available_matches, "user_id": user.id}
        
    async def show_match(self, user:User, match_id:int, s:AsyncSession):
        
            repo = MatchRepo(s)
            result = await repo.show_match(match_id)
            if result is None:
                return Status.MATCH_IS_NOT_FOUND
            return {"match_data": MatchSchema(match_name=result.name,
                                                description=result.description,
                                                tickets_quantity=result.tickets_quantity,
                                                tickets_price=result.tickets_price), "user_id": user.id}
    async def show_personal_account(self, user:User, s:AsyncSession):
            repo = UserRepo(s)
            user_data = await repo.find_user_by_id(user_id=user.id, with_tickets=True)
            return UserSchema(tickets=user_data.tickets,
                                  id=user_data.id,
                                  is_premium=user_data.is_premium,
                                  is_banned=user_data.is_banned,
                                  balance=user_data.balance)
    async def top_up_balance(self, user:User, balance:int, s:AsyncSession):
          
            repo = UserRepo(s)
            await repo.top_up_balance(balance=balance, user_id=user.id)
            await s.commit()
            return {"action": "success"}
        
    async def buy_premium(self, user:User, s:AsyncSession):
            user_repo = UserRepo(s)
            sub_repo = SubscriptionRepo(s)
            sub = await sub_repo.find_subscription()
            user_data = await user_repo.find_user_by_id(user_id=user.id)
            if user_data:
                user_data.balance -= sub.subscription_price
                user_data.is_premium = True
                await s.commit()
                return {"action":"success"}
            
    async def buy_ticket(self, user:User, match_id:int, s:AsyncSession):
        match_repo = MatchRepo(s)
        user_repo = UserRepo(s)
        ticket_repo = TicketRepo(s)
        user_data = await user_repo.find_user_by_id(user.id) 
        match = await match_repo.show_match(match_id)
        if match is None:
            return Status.MATCH_IS_NOT_FOUND
        if not _sync_match_availability:
            await s.commit()
            return Status.ITEM_IS_OUT_OF_STOCK   
        if user_data.is_premium is True:
            price = int(match.tickets_price * 0.8)
        else:
            price = match.tickets_price       
        if user_data.balance < price:
            return Status.INSUFFICIENT_FUNDS
        user_data.balance -= price
        match.tickets_quantity -= 1
        if not _sync_match_availability:
            await ticket_repo.create_ticket(ticket_price=price, match=match, user=user_data)
            await s.commit()
            return {"action":"ticket purchased"}