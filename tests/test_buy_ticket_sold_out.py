def test_buy_ticket_sold_out(client, db, user, match):
    match.tickets_quantity = 0
    db.results = [user, match, user.id, None]
    response = client.post("/buy_ticket", params={"match_id": match.id})

    assert response.status_code == 400
    assert not db.results
    assert response.json() == {"detail": "bad request"}
    assert not db.added
