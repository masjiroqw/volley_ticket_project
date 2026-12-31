def test_register_duplicate_email(client, db, user, creds):
    db.results = [user]
    response = client.post("/register", json=creds)

    assert response.status_code == 409
    assert response.json() == {"detail": "user already exists"}
    assert not db.added
