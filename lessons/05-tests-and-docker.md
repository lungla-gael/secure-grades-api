# Lesson 5: Prove it with tests, ship it with Docker

**Goal:** turn "I think it's secure" into checks that run on every push.

## Test the attacks, not just the happy path

Open `tests/test_api.py`. Most of the tests try to break the rules:

- a wrong password gets 401
- an unknown username gets the exact same error as a wrong password
- a forged token gets 401
- the stored password isn't the real one
- a student can't create users or grades
- a student can't read a classmate's grades
- a score of 25 is rejected
- the 6th login attempt in a minute gets 429

Run them:

```bash
pytest -q
```

Months from now, someone will delete a role check by accident while fixing something else. When they do, a test goes red and the broken code never reaches a real school.

## Run tests on every push

`.github/workflows/tests.yml` runs the suite on GitHub Actions for every push and pull request. See the green tick? That's it.

## Docker

```bash
docker build -t secure-grades-api .
docker run -p 8000:8000 \
  -e JWT_SECRET=your-long-random-secret \
  -e ADMIN_USERNAME=admin -e ADMIN_PASSWORD=choose-a-long-password \
  secure-grades-api
```

One small detail in the `Dockerfile`. The app runs as an ordinary user called `api`, not as root, so if someone does break in, they land in a room with very little in it.

## Where to go next

- Move the rate limiter's counts into Redis
- Add refresh tokens so users don't log in every 30 minutes
- Log every grade change: who changed what, and when
- Swap SQLite for PostgreSQL

Pick one. Write the test first.
