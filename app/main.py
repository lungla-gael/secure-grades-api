"""Secure Grades API: the finished code for all 5 lessons."""
import os
import sqlite3
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm

from app.db import get_conn, init_db
from app.schemas import GradeCreate, GradeOut, Token, UserCreate, UserOut
from app.security import (
    create_token,
    get_current_user,
    hash_password,
    login_limiter,
    require_role,
    verify_password,
)


def create_first_admin() -> None:
    """If the database is empty, create one admin from environment variables."""
    username = os.getenv("ADMIN_USERNAME")
    password = os.getenv("ADMIN_PASSWORD")
    if not (username and password):
        return
    with get_conn() as conn:
        if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, 'admin')",
                (username, hash_password(password)),
            )


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    create_first_admin()
    yield


app = FastAPI(title="Secure Grades API", lifespan=lifespan)


# ---- Lesson 2: log in ----
@app.post("/auth/login", response_model=Token)
def login(request: Request, form: OAuth2PasswordRequestForm = Depends()):
    client = request.client.host if request.client else "unknown"
    login_limiter.check(f"{client}:{form.username}")
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, password_hash, role FROM users WHERE username = ?", (form.username,)
        ).fetchone()
    # Same message whether the user exists or not, so attackers can't list usernames.
    if row is None or not verify_password(form.password, row["password_hash"]):
        raise HTTPException(status_code=401, detail="Wrong username or password")
    return Token(access_token=create_token(row["id"], row["role"]))


@app.get("/me", response_model=UserOut)
def me(user: dict = Depends(get_current_user)):
    return user


# ---- Lesson 3: only admins create accounts ----
@app.post("/users", response_model=UserOut, status_code=201)
def create_user(body: UserCreate, _admin: dict = Depends(require_role("admin"))):
    try:
        with get_conn() as conn:
            cur = conn.execute(
                "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
                (body.username, hash_password(body.password), body.role),
            )
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="That username is taken")
    return UserOut(id=cur.lastrowid, username=body.username, role=body.role)


# ---- Lesson 3: teachers record grades ----
@app.post("/grades", response_model=GradeOut, status_code=201)
def add_grade(body: GradeCreate, teacher: dict = Depends(require_role("teacher", "admin"))):
    with get_conn() as conn:
        student = conn.execute(
            "SELECT role FROM users WHERE id = ?", (body.student_id,)
        ).fetchone()
        if student is None or student["role"] != "student":
            raise HTTPException(status_code=404, detail="No student with that id")
        cur = conn.execute(
            "INSERT INTO grades (student_id, subject, score, teacher_id) VALUES (?, ?, ?, ?)",
            (body.student_id, body.subject, body.score, teacher["id"]),
        )
    return GradeOut(id=cur.lastrowid, teacher_id=teacher["id"], **body.model_dump())


# ---- Lesson 3: students see only their own grades ----
@app.get("/grades/me", response_model=list[GradeOut])
def my_grades(student: dict = Depends(require_role("student"))):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM grades WHERE student_id = ? ORDER BY id", (student["id"],)
        ).fetchall()
    return [dict(r) for r in rows]


@app.get("/grades/student/{student_id}", response_model=list[GradeOut])
def student_grades(student_id: int, _staff: dict = Depends(require_role("teacher", "admin"))):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM grades WHERE student_id = ? ORDER BY id", (student_id,)
        ).fetchall()
    return [dict(r) for r in rows]
