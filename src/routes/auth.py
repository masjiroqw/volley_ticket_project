
from fastapi import APIRouter, HTTPException

from exceptions import InvalidCredentialsError, UserAlreadyExistsError
from src.schema.auth_schema import CredsSchema
from src.services.auth_service import AuthService

auth_router = APIRouter()

@auth_router.post("/register")
async def register(creds:CredsSchema) -> dict:
    service = AuthService()
    try:
        token = await service.register(creds=creds)
    except UserAlreadyExistsError:
        raise HTTPException(status_code=409, detail="user already exists")
    return {"access_token": token, "token_type": "bearer"}
    

@auth_router.post("/login")
async def login(creds:CredsSchema) -> dict:
    service = AuthService()
    try:
        token = await service.login(creds=creds) 
    except InvalidCredentialsError:
        raise HTTPException(status_code=401, detail="invalid email or password")
    return {"access_token": token, "token_type": "bearer"}

        
    
