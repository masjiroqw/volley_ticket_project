
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.database.models import User


class UserRepo:
    def __init__(self, session:AsyncSession) -> None:
        self.session = session
    
    async def find_user(self, email:str) -> User|None:
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)   
        return result.scalar_one_or_none()
    
    async def find_user_by_id(self, user_id:int, with_tickets:bool = False) -> User|None:
        query = select(User).where(User.id == user_id)
        if with_tickets:
            query = query.options(selectinload(User.tickets))
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
            
    async def save_user(self, email:str, hash:str) -> dict:
        
        stmt = User(email=email, hash_password=hash)
        self.session.add(stmt)
        await self.session.commit()
        return {"action": "success"}

    async def top_up_balance(self, balance:int, user_id:int):
        user = await self.find_user_by_id(user_id)
        user.balance = balance
    
    async def withdraw_balance(self, user_id:int, price:int):
        stmt = update(User).where(User.id == user_id, User.balance >= price).values(balance = User.balance - price).returning(User.id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()