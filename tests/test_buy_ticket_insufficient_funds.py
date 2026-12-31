def test_buy_ticket_insufficient_funds(client, db, user, match):
    user.balance = 0
    db.results = [user, match, None]
    response = client.post("/buy_ticket", params={"match_id": match.id})

    assert response.status_code == 400
    assert not db.results
    assert response.json() == {"detail": "bad request"}
    assert not db.added
