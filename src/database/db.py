import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase



load_dotenv()


class Base(DeclarativeBase):
    pass

engine = create_async_engine(os.environ['DB_CONN'])

session = async_sessionmaker(engine, expire_on_commit=False)