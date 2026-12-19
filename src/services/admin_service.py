from src.database.models import User
import os
from dotenv import load_dotenv
from enum import Enum
from sqlalchemy.ext.asyncio import AsyncSession
from deps import get_current_user, get_session, get_current_admin
from src.database.db import session
from src.database.models import User
from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.subscription_repo import SubscriptionRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.create_match_schema import CreateMatchSchema
from src.database.unitofwork.uow import UOW
load_dotenv()



class AdminService:
    async def create_match(self,data:CreateMatchSchema, uow:UOW):
        
        await uow.match_repo.create_match(name=data.name,
                              description=data.description,
                               target_time=data.target_time,
                              tickets_quantity=data.tickets_quantity,
                              tickets_price=data.tickets_price)
        return {"action": "success"}
        
    
    async def set_sub_price(self, price:int, uow:UOW):
            await uow.sub_repo.create_sub_data(price=price)
            return {"action": "success"}
        
    async def ban_user(self, id_for_ban:int,uow:UOW)->dict:
            user_data = await uow.user_repo.find_user_by_id(user_id=id_for_ban, with_tickets=False)
            user_data.is_banned = True
            await uow.commit()
            return {"action":"success"}