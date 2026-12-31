from src.database.models import Ticket


def test_buy_ticket_premium(client, db, user, match):
    user.is_premium = True
    db.results = [user, match, user.id, match.id]
    response = client.post("/buy_ticket", params={"match_id": match.id})

    assert response.status_code == 200
    assert not db.results
    ticket, = db.added
    assert isinstance(ticket, Ticket)
    assert ticket.user is user
    assert ticket.match is match
    assert ticket.ticket_price == 400
