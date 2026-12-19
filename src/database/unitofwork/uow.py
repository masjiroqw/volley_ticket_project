from src.database.repositories.user_repo import UserRepo
from src.database.repositories.ticket_repo import TicketRepo
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.subscription_repo import SubscriptionRepo
from sqlalchemy.ext.asyncio import AsyncSession



    
class UOW:
    def __init__(self, 
                 s:AsyncSession,) -> None:
        self.s = s 
        self.user_repo = UserRepo(s)
        self.match_repo = MatchRepo(s)
        self.ticket_repo = TicketRepo(s)
        self.sub_repo = SubscriptionRepo(s)

    async def commit(self) -> None:
        await self.s.commit()
        
    async def rollback(self) -> None:
        await self.s.rollback()
    