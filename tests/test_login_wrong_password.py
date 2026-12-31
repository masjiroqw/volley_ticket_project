from pwdlib import PasswordHash


def test_login_wrong_password(client, db, user, creds):
    user.hash_password = PasswordHash.recommended().hash("another-password")
    db.results = [user]
    response = client.post("/login", json=creds)

    assert response.status_code == 401
    assert response.json() == {"detail": "invalid email or password"}
