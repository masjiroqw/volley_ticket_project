from contextlib import nullcontext
from types import SimpleNamespace

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

with pytest.MonkeyPatch.context() as env:
    env.setenv("DB_CONN", "postgresql+asyncpg://localhost/test")
    from deps import get_current_user, get_session
    from src.database.models import Match, User
    from src.routes.auth import auth_router
    from src.routes.consumer import consumer_router


class FakeSession:
    def __init__(self):
        self.results = []
        self.added = []
        self.committed = False

    async def execute(self, statement):
        value = self.results.pop(0)
        return SimpleNamespace(scalar_one_or_none=lambda: value)

    def add(self, obj):
        self.added.append(obj)

    async def commit(self):
        self.committed = True

    async def refresh(self, obj):
        pass

    def begin(self):
        return nullcontext()


@pytest.fixture
def db():
    return FakeSession()


@pytest.fixture
def creds():
    return {"email": "fan@example.com", "password": "test-password"}


@pytest.fixture
def user(creds):
    return User(id=7, email=creds["email"], is_premium=False, balance=1000)


@pytest.fixture
def match():
    return Match(id=3, tickets_price=500, tickets_quantity=1)


@pytest.fixture
def secret(monkeypatch):
    key = "test-only-signing-key-for-volleyball-api"
    monkeypatch.setenv("SECRET_KEY", key)
    return key


@pytest.fixture
def client(monkeypatch, db, user, secret):
    monkeypatch.setattr("src.services.auth_service.session", lambda: nullcontext(db))
    app = FastAPI()
    app.include_router(auth_router)
    app.include_router(consumer_router)
    app.dependency_overrides[get_session] = lambda: db
    app.dependency_overrides[get_current_user] = lambda: user
    with TestClient(app) as test_client:
        yield test_client
