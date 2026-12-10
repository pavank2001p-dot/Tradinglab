from app import config, db


def _signup(client, email, ip="203.0.113.1"):
    return client.post("/auth/signup", json={"email": email, "password": "goldbug123"}, headers={"x-gl-client-ip": ip})


def _login(client, email, password, ip="203.0.113.1"):
    return client.post("/auth/login", json={"email": email, "password": password}, headers={"x-gl-client-ip": ip})


def test_wrong_passwords_lock_the_account_for_a_while(client, monkeypatch):
    monkeypatch.setattr(config, "LOGIN_FAILS_PER_EMAIL", 3)
    assert _signup(client, "ana@example.com").status_code == 201
    client.cookies.clear()
    for _ in range(3):
        assert _login(client, "ana@example.com", "wrong-pass").status_code == 401
    # Even the right password waits now, so a lucky guess isn't confirmed; other addresses don't help.
    r = _login(client, "ANA@example.com", "goldbug123", ip="198.51.100.9")
    assert r.status_code == 429
    assert "reset your password" in r.json()["detail"]
    assert 0 < int(r.headers["retry-after"]) <= config.LOGIN_WINDOW_MINUTES * 60

    # Once the window has passed, the account opens again.
    with db.conn() as c:
        c.execute("UPDATE auth_attempts SET at = at - interval '16 minutes'")
    assert _login(client, "ana@example.com", "goldbug123").status_code == 200


def test_a_good_sign_in_clears_earlier_misses(client, monkeypatch):
    monkeypatch.setattr(config, "LOGIN_FAILS_PER_EMAIL", 3)
    _signup(client, "bo@example.com")
    client.cookies.clear()
    for _ in range(2):
        assert _login(client, "bo@example.com", "wrong-pass").status_code == 401
    assert _login(client, "bo@example.com", "goldbug123").status_code == 200
    for _ in range(2):
        assert _login(client, "bo@example.com", "wrong-pass").status_code == 401
    assert _login(client, "bo@example.com", "goldbug123").status_code == 200


def test_one_address_trying_many_accounts_is_slowed(client, monkeypatch):
    monkeypatch.setattr(config, "LOGIN_FAILS_PER_IP", 4)
    for i in range(4):
        assert _login(client, f"user{i}@example.com", "guess-123", ip="192.0.2.7").status_code == 401
    assert _login(client, "user9@example.com", "guess-123", ip="192.0.2.7").status_code == 429
    # Someone else on another address is unaffected.
    assert _login(client, "user9@example.com", "guess-123", ip="192.0.2.8").status_code == 401


def test_sign_ups_per_address_are_capped(client, monkeypatch):
    monkeypatch.setattr(config, "SIGNUPS_PER_IP_HOUR", 2)
    assert _signup(client, "a1@example.com").status_code == 201
    assert _signup(client, "a2@example.com").status_code == 201
    r = _signup(client, "a3@example.com")
    assert r.status_code == 429
    assert "new accounts" in r.json()["detail"]
    with db.conn() as c:
        assert c.execute("SELECT count(*) AS n FROM users WHERE email = 'a3@example.com'").fetchone()["n"] == 0
    assert _signup(client, "a3@example.com", ip="203.0.113.2").status_code == 201


def test_reset_requests_per_address_are_capped(client, monkeypatch):
    monkeypatch.setattr(config, "RESETS_PER_IP_HOUR", 2)
    for _ in range(2):
        assert client.post("/auth/password/forgot", json={"email": "x@example.com"}, headers={"x-gl-client-ip": "192.0.2.1"}).status_code == 202
    assert client.post("/auth/password/forgot", json={"email": "x@example.com"}, headers={"x-gl-client-ip": "192.0.2.1"}).status_code == 429


def test_limit_of_zero_turns_it_off(client, monkeypatch):
    monkeypatch.setattr(config, "LOGIN_FAILS_PER_EMAIL", 0)
    monkeypatch.setattr(config, "LOGIN_FAILS_PER_IP", 0)
    for _ in range(12):
        assert _login(client, "nobody@example.com", "guess-123").status_code == 401
