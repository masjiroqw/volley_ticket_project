def test_buy_ticket_not_found(client, db, user, match):
    db.results = [user, None]
    response = client.post("/buy_ticket", params={"match_id": match.id})

    assert response.status_code == 404
    assert not db.results
    assert response.json() == {"detail": "not found"}
    assert not db.added
