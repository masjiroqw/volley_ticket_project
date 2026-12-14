from pydantic import BaseModel

from src.database.models import Ticket


class UserSchema(BaseModel):
    tickets: list[Ticket]
    user_id: int
    is_premium: bool
    is_banned: bool
    balance: int