from pydantic import BaseModel, Field

class MatchSchema(BaseModel):
    match_name:str
    description:str
    tickets_quantity:int
    tickets_price:int