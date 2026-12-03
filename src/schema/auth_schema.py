from pydantic import BaseModel


class Creds(BaseModel):
    email:str
    password:str