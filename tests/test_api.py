"""Lesson 5: tests that prove the security rules hold."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "test.db"))
    monkeypatch.setenv("ADMIN_USERNAME", "admin")
    monkeypatch.setenv("ADMIN_PASSWORD", "admin-password-123")
    import importlib

    import app.db, app.security, app.main

    importlib.reload(app.db)
    importlib.reload(app.security)
    importlib.reload(app.main)
    with TestClient(app.main.app) as c:
        yield c


def login(client, username, password):
    r = client.post("/auth/login", data={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def make_user(client, admin, username, role):
    r = client.post(
        "/users",
        json={"username": username, "password": f"{username}-password-1", "role": role},
        headers=admin,
    )
    assert r.status_code == 201, r.text
    return r.json()["id"]


def test_wrong_password_is_rejected(client):
    r = client.post("/auth/login", data={"username": "admin", "password": "nope-nope-nope"})
    assert r.status_code == 401


def test_unknown_user_gets_same_message(client):
    a = client.post("/auth/login", data={"username": "admin", "password": "wrong-pass-123"})
    b = client.post("/auth/login", data={"username": "ghost", "password": "wrong-pass-123"})
    assert a.json() == b.json()


def test_no_token_no_access(client):
    assert client.get("/me").status_code == 401


def test_forged_token_is_rejected(client):
    r = client.get("/me", headers={"Authorization": "Bearer not.a.real.token"})
    assert r.status_code == 401


def test_password_is_stored_hashed(client):
    from app.db import get_conn

    with get_conn() as conn:
        stored = conn.execute("SELECT password_hash FROM users WHERE username='admin'").fetchone()[0]
    assert stored != "admin-password-123"
    assert stored.startswith("$2")


def test_student_cannot_create_users_or_grades(client):
    admin = login(client, "admin", "admin-password-123")
    sid = make_user(client, admin, "ama", "student")
    student = login(client, "ama", "ama-password-1")
    r = client.post(
        "/users", json={"username": "x_x", "password": "x" * 12, "role": "admin"}, headers=student
    )
    assert r.status_code == 403
    r = client.post(
        "/grades", json={"student_id": sid, "subject": "Maths", "score": 20}, headers=student
    )
    assert r.status_code == 403


def test_teacher_grades_and_student_sees_only_their_own(client):
    admin = login(client, "admin", "admin-password-123")
    make_user(client, admin, "mr_tabe", "teacher")
    ama = make_user(client, admin, "ama", "student")
    bih = make_user(client, admin, "bih", "student")
    teacher = login(client, "mr_tabe", "mr_tabe-password-1")

    for sid, score in [(ama, 15.5), (bih, 12)]:
        r = client.post(
            "/grades", json={"student_id": sid, "subject": "Physics", "score": score}, headers=teacher
        )
        assert r.status_code == 201

    mine = client.get("/grades/me", headers=login(client, "ama", "ama-password-1")).json()
    assert [g["score"] for g in mine] == [15.5]


def test_student_cannot_read_another_students_grades(client):
    admin = login(client, "admin", "admin-password-123")
    bih = make_user(client, admin, "bih", "student")
    make_user(client, admin, "ama", "student")
    ama = login(client, "ama", "ama-password-1")
    assert client.get(f"/grades/student/{bih}", headers=ama).status_code == 403


def test_bad_input_is_rejected(client):
    admin = login(client, "admin", "admin-password-123")
    make_user(client, admin, "mr_tabe", "teacher")
    sid = make_user(client, admin, "ama", "student")
    teacher = login(client, "mr_tabe", "mr_tabe-password-1")
    for body in [
        {"student_id": sid, "subject": "Maths", "score": 25},  # above 20
        {"student_id": sid, "subject": "Maths", "score": -1},
        {"student_id": sid, "subject": "", "score": 10},
    ]:
        assert client.post("/grades", json=body, headers=teacher).status_code == 422
    weird_name = {"username": "x'; DROP TABLE users;--", "password": "x" * 12, "role": "student"}
    assert client.post("/users", json=weird_name, headers=admin).status_code == 422


def test_login_is_rate_limited(client):
    codes = [
        client.post("/auth/login", data={"username": "admin", "password": "guess-guess-1"}).status_code
        for _ in range(6)
    ]
    assert codes[:5] == [401] * 5
    assert codes[5] == 429
