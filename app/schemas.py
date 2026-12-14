"""Request and response shapes. Pydantic rejects bad input before our code runs (lesson 4)."""
from typing import Literal

from pydantic import BaseModel, Field


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    password: str = Field(min_length=10, max_length=128)
    role: Literal["student", "teacher", "admin"]


class UserOut(BaseModel):
    id: int
    username: str
    role: str


class GradeCreate(BaseModel):
    student_id: int = Field(gt=0)
    subject: str = Field(min_length=2, max_length=50)
    score: float = Field(ge=0, le=20)  # Cameroonian schools mark out of 20


class GradeOut(BaseModel):
    id: int
    student_id: int
    subject: str
    score: float
    teacher_id: int


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
