
import datetime
import os

import jwt
from fastapi import HTTPException
from pwdlib import PasswordHash

from database.db import session
from database.repository import AuthRepo
from src.schema.auth_schema import Creds


class AuthService:
    
        
    async def authorize(self, creds:Creds) -> str:
        async with session() as s:
            auth = AuthRepo(s) 
            user = await auth.find_user(email=creds.email)
            if user is not None:
                raise HTTPException(status_code=409, detail="user already exists")
            password_hash = PasswordHash.recommended()
            hash = password_hash.hash(password=creds.password)
            await auth.save_user(email=creds.email, hash=hash)
            return await self.create_access_token(user_id=user)
            
    async def create_access_token(self, user_id:int) -> str:
        now = datetime.datetime.now()
        expire = now + datetime.timedelta(minutes=30)
        payload = {
            "sub": str(user_id),
            "exp": expire
        }
        encoded = jwt.encode(payload, 
                             os.environ["SECRET_KEY"],  
                             algorithm="HS256",
                             )
        return encoded
        

        