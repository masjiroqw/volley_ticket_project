from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.models import User


class UserRepo:
    def __init__(self, session:AsyncSession) -> None:
        self.session = session
    
    async def find_user(self, email:str) -> User|None:
        query = select(User).where(User.email == email)
        result = await self.session.execute(query)   
        return result.scalar_one_or_none()
    
    async def find_user_by_id(self, user_id:int) -> User|None:
            query = select(User).where(User.id == user_id)
            result = await self.session.execute(query)   
            return result.scalar_one_or_none()
     
    async def save_user(self, email:str, hash:str) -> dict:
        
        stmt = User(email=email, hash_password=hash)
        self.session.add(stmt)
        await self.session.commit()
        return {"action": "success"}
    