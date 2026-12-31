import jwt
from pwdlib import PasswordHash


def test_register(client, db, user, creds, secret):
    db.results = [None, user]
    response = client.post("/register", json=creds)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    token = response.json()["access_token"]
    assert jwt.decode(token, secret, algorithms=["HS256"])["sub"] == str(user.id)
    saved, = db.added
    assert saved.email == creds["email"]
    assert PasswordHash.recommended().verify(creds["password"], saved.hash_password)
    assert db.committed
