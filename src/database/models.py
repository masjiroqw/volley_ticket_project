import datetime

from sqlalchemy import DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database.db import Base


class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    tickets: Mapped[list["Ticket"]] = relationship(back_populates="user")
    is_admin: Mapped[bool] = mapped_column(default=False)
    is_premium: Mapped[bool] = mapped_column(default=False)
    is_banned: Mapped[bool] = mapped_column(default=False)
    balance: Mapped[int] = mapped_column(default=0)
    email: Mapped[str] = mapped_column(nullable=False, unique=True)
    hash_password: Mapped[str] = mapped_column(String(256), nullable=False)

class Subscription(Base):
    __tablename__ = 'subscription'
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=False)
    subscription_price:  Mapped[int] = mapped_column(nullable=False)
    
    

class Match(Base):
    __tablename__ = 'matches'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    is_available: Mapped[bool] = mapped_column(default=True)
    description: Mapped[str] = mapped_column(String(1000), nullable=True)
    target_time: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    tickets_quantity: Mapped[int] = mapped_column(nullable=False)
    tickets_price: Mapped[int] = mapped_column(nullable=False)
    tickets: Mapped[list["Ticket"]] = relationship(back_populates="match")

    
class Ticket(Base):
    __tablename__ = 'tickets'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id'))
    match_id: Mapped[int] = mapped_column(ForeignKey('matches.id'))
    ticket_price: Mapped[int] = mapped_column(nullable=False)
    user: Mapped["User"] = relationship(back_populates="tickets")
    match: Mapped["Match"] = relationship(back_populates="tickets")
