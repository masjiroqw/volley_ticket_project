from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import Subscription


class SubscriptionRepo:
    def __init__(self, session:AsyncSession) -> None:
        self.session = session
    async def create_sub_data(self, price:int):
        sub = Subscription(subscription_price=price)
        self.session.add(sub)
        
    async def find_subscription(self, sub_id:int=1):
        query = select(Subscription).where(Subscription.id == sub_id)
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
        