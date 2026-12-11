from pydantic import BaseModel


class CredsSchema(BaseModel):
    email:str
    password:str