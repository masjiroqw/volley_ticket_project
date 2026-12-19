import os

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy.ext.asyncio import AsyncSession
from src.database.db import session
from src.database.models import User
from src.database.repositories.user_repo import UserRepo
from src.database.unitofwork.uow import UOW
load_dotenv()
bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
)-> User:
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = jwt.decode(token, os.environ["SECRET_KEY"], algorithms=os.environ["ALGORITHM"])
        user_id_raw = payload.get("sub")
        if user_id_raw is None:
            raise credentials_exception
        user_id = int(user_id_raw)
    except (InvalidTokenError, ValueError, TypeError):
        raise credentials_exception

    async with session() as s:
        repo = UserRepo(s)
        user = await repo.find_user_by_id(user_id=user_id) 

    if user is None:
        raise credentials_exception
    
    if user.is_banned is True:
        raise HTTPException(status_code=403, detail="Forbidden")

    return user

async def get_session():
    async with session() as s:
        yield s 
        
async def get_current_admin(user:User=Depends(get_current_user)):
    if not user.is_admin:
        return HTTPException(status_code=403, detail="Forbidden")

async def get_uow(s:AsyncSession=Depends(get_session)):
    return UOW(s)

    