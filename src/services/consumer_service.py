from enum import Enum


from sqlalchemy.ext.asyncio import AsyncSession
from exceptions import MatchIsNotFoundError, InsufficientFundsError,ItemIsOutOfStockError
from src.database.repositories.subscription_repo import SubscriptionRepo
from src.database.models import Match, User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.show_match_schema import MatchSchema
from src.schema.user_schema import UserSchema





      
class ConsumerService:  
    def __init__(self, session:AsyncSession) -> None:
        self.session = session
    
        
    async def show_all_matches(self, user:User) -> dict|Enum:
            match_repo = MatchRepo(self.session)
            matches = await match_repo.show_matches()
            if matches is None:
                raise MatchIsNotFoundError
            available_matches = [match.id for match in matches]
            return {"available_matches": available_matches, "user_id": user.id}
        
    async def show_match(self, user:User, match_id:int) -> dict:
            match_repo = MatchRepo(self.session)
            result = await match_repo.show_match(match_id)
            if result is None:
                raise MatchIsNotFoundError
            return {"match_data": MatchSchema(match_name=result.name,
                                                description=result.description,
                                                tickets_quantity=result.tickets_quantity,
                                                tickets_price=result.tickets_price), "user_id": user.id}
    async def show_personal_account(self, user:User) -> UserSchema:
            user_repo = UserRepo(self.session)
            user_data = await user_repo.find_user_by_id(user_id=user.id, with_tickets=True)
            return UserSchema(tickets=user_data.tickets,
                                  id=user_data.id,
                                  is_premium=user_data.is_premium,
                                  is_banned=user_data.is_banned,
                                  balance=user_data.balance)
            
    async def top_up_balance(self, user:User, balance:int) -> dict:
            user_repo = UserRepo(self.session)
            await user_repo.top_up_balance(balance=balance, user_id=user.id)
            await self.session.commit()
            return {"action": "success"}
       
    async def buy_premium(self, user:User) -> dict:
            sub_repo = SubscriptionRepo(self.session)
            user_repo = UserRepo(self.session)
            sub = await sub_repo.find_subscription()
            user_data = await user_repo.find_user_by_id(user_id=user.id)
            if user_data:
                if user_data.balance < sub.subscription_price:
                    raise InsufficientFundsError
                user_data.balance -= sub.subscription_price
                user_data.is_premium = True
                await self.session.commit()
                return {"action":"success"}
            
    async def buy_ticket(self, user:User, match_id:int) -> dict:
        user_repo = UserRepo(self.session)
        match_repo = MatchRepo(self.session)
        ticket_repo = TicketRepo(self.session)
        async with self.session.begin():
            user_data = await user_repo.find_user_by_id(user.id) 
            match = await match_repo.show_match(match_id)
            if match is None:
                raise MatchIsNotFoundError
            if user_data.is_premium is True:
                price = int(match.tickets_price * 0.8)
            else:
                price = match.tickets_price       
            new_balance = await user_repo.withdraw_balance(user_id=user_data.id, price=price)
            if new_balance is None:
                raise InsufficientFundsError
            tickets = await match_repo.decrement_tickets(match_id=match.id)
            if tickets is None:
                raise ItemIsOutOfStockError
            await ticket_repo.create_ticket(ticket_price=price, match=match, user=user_data)
            return {"action":"ticket purchased"}    