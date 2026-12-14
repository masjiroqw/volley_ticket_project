
import datetime
import os

import jwt
from fastapi import HTTPException
from pwdlib import PasswordHash

from exceptions import InvalidCredentialsError, UserAlreadyExistsError
from src.database.db import session
from src.database.repositories.user_repo import UserRepo
from src.schema.auth_schema import CredsSchema


class AuthService:
    
        
    async def register(self, creds:CredsSchema) -> str:
        async with session() as s:
            auth = UserRepo(s) 
            user = await auth.find_user(email=creds.email)
            if user is not None:
                raise UserAlreadyExistsError()
            hash = await self.hash_pass(password=creds.password)
            await auth.save_user(email=creds.email, hash=hash)
            user = await auth.find_user(email=creds.email)
            return await self.create_access_token(user_id=user.id)
        
    async def login(self, creds:CredsSchema) -> str:
        async with session() as s:
            auth = UserRepo(s) 
            user = await auth.find_user(email=creds.email)
            if user is None:
                raise InvalidCredentialsError()
            verify = await self.verify_pass(password=creds.password, hash=user.hash_password)
            if verify: 
                return await self.create_access_token(user_id=user.id)
            raise InvalidCredentialsError()
            
    @staticmethod
    async def hash_pass(password:str) -> str:
        password_hash = PasswordHash.recommended()
        hash = password_hash.hash(password=password)
        return hash
    
    @staticmethod
    async def verify_pass(password:str, hash:str):
        password_hash = PasswordHash.recommended()
        return password_hash.verify(password, hash) #Вернет True в случае успеха
        
        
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
        

        