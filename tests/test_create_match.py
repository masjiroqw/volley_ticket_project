import asyncio

from src.database.models import Match
from src.schema.create_match_schema import CreateMatchSchema
from src.services.admin_service import AdminService


def test_create_match(db):
    data = CreateMatchSchema(
        name="North vs South",
        description="Final",
        target_time="2030-05-01T18:00:00Z",
        tickets_quantity=100,
        tickets_price=500,
    )
    result = asyncio.run(AdminService(db).create_match(data))

    assert result == {"action": "success"}
    match, = db.added
    assert isinstance(match, Match)
    assert match.name == data.name
    assert match.tickets_quantity == data.tickets_quantity
    assert match.tickets_price == data.tickets_price
    assert db.committed
