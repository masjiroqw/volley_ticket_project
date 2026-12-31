import datetime

from sqlalchemy import select, update, case
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Match


class MatchRepo():
    def __init__(self, session:AsyncSession) -> None:
        self.session = session
        
    async def create_match(self, 
                           name:str,
                           description:str,
                           target_time:datetime.datetime,
                           tickets_quantity:int,
                           tickets_price:int
                           ) -> None:
        match =  Match(name=name,
                      description=description,
                      target_time=target_time,
                      tickets_quantity=tickets_quantity,
                      tickets_price=tickets_price)
        self.session.add(match)
        await self.session.commit()
        await self.session.refresh(match)
        
    async def show_matches(self):
        stmt = select(Match) 
        result = await self.session.execute(stmt)
        return result.scalars().all()
    
    async def show_match(self, match_id:int) -> Match|None:
        stmt = select(Match).where(Match.id == match_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
    async def decrement_tickets(self,match_id:int):
        stmt = update(Match).where(Match.id == match_id, Match.tickets_quantity > 0).values(tickets_quantity=Match.tickets_quantity - 1, is_available=case((Match.tickets_quantity -1 ==0, False), else_=True)).returning(Match.id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
