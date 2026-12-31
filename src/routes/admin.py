
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from deps import get_current_admin, get_session
from src.database.models import User
from src.schema.create_match_schema import CreateMatchSchema
from src.services.admin_service import AdminService

admin_router = APIRouter()



@admin_router.post("/create_match")
async def create_match(data:CreateMatchSchema, admin:User = Depends(get_current_admin), session:AsyncSession=Depends(get_session)) -> dict:
    service = AdminService(session)
    result = await service.create_match(data=data)
    return result
    

@admin_router.post("/set_sub_price")
async def set_sub_price(
    price: int,
    session: AsyncSession = Depends(get_session),
    admin: User = Depends(get_current_admin),
) -> dict:
    service = AdminService(session)
    return await service.set_sub_price(price=price)

@admin_router.post("/ban_user")
async def ban_user(
    id_for_ban: int,
    session: AsyncSession = Depends(get_session),
    admin: User = Depends(get_current_admin),
):
    service = AdminService(session)
    return await service.ban_user(id_for_ban=id_for_ban)
