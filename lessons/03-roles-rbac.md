# Lesson 3: Roles (RBAC)

**Goal:** turn the table from lesson 1 into code that can't be skipped.

## One function guards every door

```python
def require_role(*allowed: str):
    def checker(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] not in allowed:
            raise HTTPException(status_code=403, detail="You don't have access to this")
        return user
    return checker
```

Then each endpoint says who may use it:

```python
@app.post("/grades")
def add_grade(body: GradeCreate, teacher: dict = Depends(require_role("teacher", "admin"))):
```

The check sits in the function signature. You can't forget it.

## 401 or 403?

- **401**: we don't know who you are (no token, or a bad one).
- **403**: we know exactly who you are, and the answer is no.

## A bug many school systems have

Look at how a student reads grades:

```python
@app.get("/grades/me")
def my_grades(student: dict = Depends(require_role("student"))):
    ... WHERE student_id = ?", (student["id"],)
```

The student id comes from the token, not the URL. Why does that matter? If it came from the URL, any student could swap in a classmate's id, press enter and read their marks, and the server would happily hand them over because the request looks perfectly normal. That mistake has a name: IDOR, insecure direct object reference. It's everywhere.

## Exercise

Add the `parent` role from lesson 1. A parent should see their own children's grades and nobody else's. Hint: you'll need a new table linking parents to students.
