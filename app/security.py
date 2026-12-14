"""Password hashing, JWT tokens, role checks and a login rate limiter (lessons 2-4)."""
import os
import time
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.db import get_conn

# Never hard-code this in real life. Set JWT_SECRET in the environment.
SECRET_KEY = os.getenv("JWT_SECRET", "dev-only-change-me-dev-only-change-me")
ALGORITHM = "HS256"
TOKEN_MINUTES = 30

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# ---- Lesson 2: passwords ----
def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ---- Lesson 2: tokens ----
def create_token(user_id: int, role: str) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_MINUTES)
    payload = {"sub": str(user_id), "role": role, "exp": expires}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: str = Depends(oauth2_scheme)) -> dict:
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise unauthorized
    # Look the user up again so a deleted account can't keep using an old token.
    with get_conn() as conn:
        row = conn.execute(
            "SELECT id, username, role FROM users WHERE id = ?", (int(payload["sub"]),)
        ).fetchone()
    if row is None:
        raise unauthorized
    return dict(row)


# ---- Lesson 3: roles ----
def require_role(*allowed: str):
    def checker(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] not in allowed:
            raise HTTPException(status_code=403, detail="You don't have access to this")
        return user

    return checker


# ---- Lesson 4: rate limiting ----
class RateLimiter:
    """Allow `limit` attempts per `window` seconds per key. In-memory, so one server only."""

    def __init__(self, limit: int = 5, window: int = 60):
        self.limit = limit
        self.window = window
        self.hits: dict[str, deque] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = time.monotonic()
        q = self.hits[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            raise HTTPException(status_code=429, detail="Too many login attempts. Wait a minute.")
        q.append(now)


login_limiter = RateLimiter()
