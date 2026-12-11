import datetime
from typing import Annotated

from pydantic import BaseModel, Field

PositiveInt = Annotated[int, Field(gt=0)]

class CreateMatchSchema(BaseModel):
    name:str
    description:str
    target_time:datetime.datetime
    tickets_quantity:int
    tickets_price:PositiveInt