import sqlalchemy as sa
import pytest
from fastapi.testclient import TestClient
from app.main import app, connection, hits
from app.db import meta, users, profiles
from app.seed import seed, generate
from app.catalog import catalog


@pytest.fixture
def db(tmp_path):
    engine = sa.create_engine(
        "sqlite:///" + str(tmp_path / "test.db"),
        connect_args={"check_same_thread": False},
    )
    sa.event.listen(
        engine, "connect", lambda db, record: db.execute("pragma foreign_keys=ON")
    )
    meta.create_all(engine)
    with engine.begin() as c:
        seed(c, 0)

    def override():
        with engine.begin() as c:
            yield c

    hits.clear()
    app.dependency_overrides[connection] = override
    yield engine
    app.dependency_overrides.clear()


def client():
    return TestClient(
        app,
        base_url="https://localhost",
        headers={"origin": "http://localhost:3000", "x-harmony": "1"},
    )


def signup(i):
    p, data = list(generate(42, 3, catalog()))[i]
    return dict(
        email=f"tester{i}@example.com",
        password="test-fixture-only",
        adult=True,
        terms=True,
        verify=True,
        profile=p,
    ), dict(profile=p, data=data, sensitive=True)


def test_registration(db):
    c = client()
    payload, update = signup(0)
    assert c.post("/register", json=payload | dict(adult=False)).status_code == 422
    assert (
        c.post(
            "/register", json=payload, headers={"origin": "https://example.com"}
        ).status_code
        == 403
    )
    r = c.post("/register", json=payload)
    assert r.is_success
    assert "HttpOnly" in r.headers["set-cookie"] and "Secure" in r.headers["set-cookie"]
    assert c.get("/analytics").status_code == 403
    assert c.post("/save", json=update | dict(sensitive=False)).status_code == 422
    assert c.post("/save", json=update).is_success
    assert c.post("/logout").is_success
    assert c.get("/state").status_code == 401
    assert c.post("/login", json=payload).is_success
    assert c.get("/state").json()["data"] == update["data"]
    assert c.get("/export").json()["email"] == payload["email"]
    assert c.post("/delete").is_success
    assert c.get("/state").status_code == 401
    with db.begin() as conn:
        assert not conn.scalar(sa.select(profiles.c.id))


def test_pair(db):
    a, b, outsider = client(), client(), client()
    for i, c in enumerate([a, b, outsider]):
        payload, d = signup(i)
        assert c.post("/register", json=payload).is_success
        assert c.post("/save", json=d).is_success

    def act(c, k, pid):
        return c.post("/action", json=dict(type=k, id=pid, text="hello")).status_code

    x, y = [c.get("/state").json()["profile"]["id"] for c in [a, b]]
    assert act(a, "like", y) == 403
    for c in [a, b]:
        assert c.post("/discover").is_success
    assert act(a, "like", y) == 200
    assert act(a, "message", y) == 403
    assert act(b, "like", x) == 200
    assert act(a, "message", y) == 200
    assert act(outsider, "message", y) == 403
    assert act(b, "share", x) == 200
    assert not a.get("/state").json()["matches"][0]["exposed"]
    assert act(a, "share", y) == 200
    m = b.get("/state").json()["matches"][0]
    assert m["chat"][0]["text"] == "hello" and set(m["exposed"]) == {"32", "36", "44"}
    assert act(a, "report", y) == 200
    assert act(b, "block", x) == 200
    assert act(a, "message", y) == 403
    assert a.get("/state").json()["matches"] == []
    assert y not in [r["id"] for r in a.post("/discover").json()["cards"]]
