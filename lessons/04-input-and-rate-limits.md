# Lesson 4: Bad input and brute force

**Goal:** stop bad data at the door, and make password guessing slow.

## Validate everything

`app/schemas.py` describes what good input looks like:

```python
class GradeCreate(BaseModel):
    student_id: int = Field(gt=0)
    subject: str = Field(min_length=2, max_length=50)
    score: float = Field(ge=0, le=20)  # marked out of 20
```

Send a score of 25 and you'll get a 422 error before any of our code runs. Same for -1. Usernames can only use letters, numbers and `_`, so `x'; DROP TABLE users;--` doesn't get in either.

## SQL injection

Validation helps. It isn't the real defence, though. That's in every single query:

```python
conn.execute("SELECT * FROM users WHERE username = ?", (form.username,))
```

The `?` placeholder sends the value separately from the SQL, so the database never runs it as code. Never build a query with f-strings or `+`. Not even once, not even "just for testing".

## Rate limiting

Without a limit, a script you could write in ten minutes can send thousands of login attempts a minute. `RateLimiter` in `app/security.py` allows 5 login attempts per minute for each IP and username pair. The 6th gets a **429 Too Many Requests**.

I'll be honest about its limits. It keeps counts in memory, so a restart wipes them, and it only works on one server. In production I'd keep the counts in Redis or let the reverse proxy do it.

## Exercise

Try 6 wrong logins in a row from `/docs`. Then change the limiter so it also locks the account for 15 minutes after 10 failures. What new problem does a lockout create? (Think about an attacker locking out every teacher the night before exams.)
