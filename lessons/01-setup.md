# Lesson 1: Set up and plan the API

**Goal:** get the project running and decide who is allowed to do what, before writing any endpoint.

## Why plan the rules first?

A lot of school data leaks don't come from clever hacking. A student guesses a URL and sees someone else's marks. So we start by writing the rules down.

| Who | Can do |
| --- | --- |
| Admin | Create accounts, add and read any grade |
| Teacher | Add grades, read any student's grades |
| Student | Read their own grades. Nothing else. |

Every endpoint we build has to enforce this table.

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

export ADMIN_USERNAME=admin
export ADMIN_PASSWORD=choose-a-long-password
export JWT_SECRET=$(python -c "import secrets; print(secrets.token_hex(32))")
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. FastAPI builds that page for you, and you'll use it to try every endpoint in this course.

## The database

Look at `app/db.py`. Two tables: `users` and `grades`. Notice the `CHECK` on the role column. The database itself refuses a role that isn't student, teacher or admin, so even a bug in our Python can't create a "superuser".

## Exercise

Add a `parent` role to the table above. What should a parent be able to see? Write the rule down before you touch any code. We'll come back to it in lesson 3.
