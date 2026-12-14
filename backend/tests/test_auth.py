USER = {"email": "a@example.com", "password": "secret1234"}


def register(client):
    return client.post("/api/v1/auth/register", json=USER)


def login(client, password=USER["password"]):
    return client.post("/api/v1/auth/login", data={"username": USER["email"], "password": password})


def test_register_login_and_me(client):
    created = register(client)
    assert created.status_code == 201
    assert "password" not in created.text
    token = login(client).json()["access_token"]
    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.json()["email"] == USER["email"]


def test_duplicate_email(client):
    register(client)
    assert register(client).status_code == 409


def test_wrong_password(client):
    register(client)
    assert login(client, "wrong-password").status_code == 401


def test_short_password(client):
    body = {"email": "b@example.com", "password": "short"}
    assert client.post("/api/v1/auth/register", json=body).status_code == 422


def test_bad_token(client):
    response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer nonsense"})
    assert response.status_code == 401
