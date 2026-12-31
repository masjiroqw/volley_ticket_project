
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession

from src.database.repositories.match_repo import MatchRepo
from src.database.repositories.subscription_repo import SubscriptionRepo
from src.database.repositories.user_repo import UserRepo
from src.schema.create_match_schema import CreateMatchSchema

load_dotenv()



class AdminService:
    def __init__(self, session:AsyncSession) -> None:
          self.session = session 
          
    async def create_match(self,data:CreateMatchSchema) -> dict:
        match_repo = MatchRepo(self.session)
        await match_repo.create_match(name=data.name,
                              description=data.description,
                               target_time=data.target_time,
                              tickets_quantity=data.tickets_quantity,
                              tickets_price=data.tickets_price)
        return {"action": "success"}
        
    
    async def set_sub_price(self, price:int) -> dict:
            sub_repo = SubscriptionRepo(self.session)
            await sub_repo.create_sub_data(price=price)
            await self.session.commit()
            return {"action": "success"}
        
    async def ban_user(self, id_for_ban:int)-> dict:
            user_repo = UserRepo(self.session)
            user_data = await user_repo.find_user_by_id(user_id=id_for_ban, with_tickets=False)
            user_data.is_banned = True
            await self.session.commit()
            return {"action":"success"}