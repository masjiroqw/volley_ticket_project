import jwt
from pwdlib import PasswordHash


def test_login(client, db, user, creds, secret):
    user.hash_password = PasswordHash.recommended().hash(creds["password"])
    db.results = [user]
    response = client.post("/login", json=creds)

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    token = response.json()["access_token"]
    assert jwt.decode(token, secret, algorithms=["HS256"])["sub"] == str(user.id)
