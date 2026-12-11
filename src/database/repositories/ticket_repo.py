

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Match, Ticket, User

class TicketRepo:
    def __init__(self, session:AsyncSession) -> None:
        self.session  = session
        
    async def create_ticket(self, ticket_price:int, match:Match, user:User):
       ticket = Ticket(ticker_price=ticket_price, match=match, user=user)
       self.session.add(ticket) 