# Lesson 2: Passwords and tokens

**Goal:** let users log in without ever storing a real password.

## Hash, don't store

Picture your database leaking. If you stored plain-text passwords, they're gone too, and since people reuse passwords, you've just handed over their email and Mobile Money accounts as well. Think about that for a second.

We use bcrypt (`app/security.py`):

```python
def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()
```

bcrypt adds a random salt, and it's slow on purpose. Slow is good. It turns guessing millions of passwords into something that costs an attacker real time and money.

## One error message for every failed login

```python
if row is None or not verify_password(form.password, row["password_hash"]):
    raise HTTPException(status_code=401, detail="Wrong username or password")
```

Say we replied "user not found" in one case and "wrong password" in the other. An attacker could then work out which usernames exist, and that's half their job done. So it's the same message, every time.

## Tokens

After a good login, you get back a JWT. It carries the user's id, their role and an expiry time, all signed with `JWT_SECRET`. Change one character and the signature check fails. That's it.

`get_current_user` also looks the user up in the database on every request. That way, deleting an account cuts it off at once instead of waiting for the token to expire.

## Try it

In `/docs`, click **Authorize**, log in as your admin, then call `GET /me`.

## Exercise

Lower `TOKEN_MINUTES` to 1. Log in, wait a minute, call `/me` again. What do you get, and why is that a good thing?
