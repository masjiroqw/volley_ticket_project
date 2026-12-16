from pydantic import BaseModel, ConfigDict


class TicketSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    user_id:int
    match_id:int
    ticket_price:int

class UserSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id:int
    tickets: list[TicketSchema]
    is_premium: bool
    is_banned: bool
    balance: int