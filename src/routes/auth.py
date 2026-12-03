

from yaml import Token

from main import app
from src.schema.auth_schema import Creds
from src.services.auth_service import AuthService


@app.post("/register")
async def register(creds:Creds) -> dict:
    service = AuthService()
    token = await service.authorize(creds=creds)
    return {"access_token": token, "token_type": "bearer"}
    
    
    
        
    
