# Secure Grades API

![tests](https://github.com/lungla-gael/secure-grades-api/actions/workflows/tests.yml/badge.svg)

A short course where you build a school grades API with security built in from the first line. There are 5 lessons, each with working code and tests.

I wrote it from two jobs I do. I build and run [Inscola](https://inscola.app), a school management platform used by 3,000 students in Cameroon. I also teach CompTIA Security+. This course is where those two meet.

## What you'll build

An API where admins create accounts, teachers record marks out of 20, and students see their own marks and nobody else's.

| Lesson | Topic | What you learn |
| --- | --- | --- |
| [1](lessons/01-setup.md) | Set up and plan | Write the access rules before any code |
| [2](lessons/02-passwords-and-tokens.md) | Passwords and tokens | bcrypt hashing, JWTs, safe error messages |
| [3](lessons/03-roles-rbac.md) | Roles (RBAC) | 401 vs 403, and the IDOR bug most school systems have |
| [4](lessons/04-input-and-rate-limits.md) | Bad input and brute force | Validation, SQL injection, rate limiting |
| [5](lessons/05-tests-and-docker.md) | Tests and Docker | Testing the attacks, CI, a non-root container |

Each lesson ends with an exercise. Some of them have no single right answer, on purpose.

## Quick start

```bash
pip install -r requirements.txt
export ADMIN_USERNAME=admin ADMIN_PASSWORD=choose-a-long-password
export JWT_SECRET=$(python -c "import secrets; print(secrets.token_hex(32))")
uvicorn app.main:app --reload
```

Then open http://127.0.0.1:8000/docs.

Run the tests with `pytest -q`. There are 10, and 8 of them try to break in.

## Built with

Python, FastAPI, SQLite, bcrypt, PyJWT, pytest, Docker, GitHub Actions.

## About me

I'm Gaël, a full-stack engineer and security instructor in Douala, Cameroon. I'm open to remote backend, full-stack and security roles. You can reach me at gaelshiyla18@gmail.com or on [LinkedIn](https://www.linkedin.com/in/lungla-gael).
