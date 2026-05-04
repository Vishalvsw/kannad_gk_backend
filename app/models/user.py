from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum

class UserRole(str, Enum):
    USER = "user"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"

class QuizHistory(BaseModel):
    quiz_id: str
    score: int
    total_questions: int
    percentage: float
    date: datetime = Field(default_factory=datetime.now)

class UserModel(BaseModel):
    id: Optional[str] = None
    name: str
    email: EmailStr
    image: Optional[str] = None
    instagram_id: Optional[str] = None
    instagram_verified: bool = False
    role: UserRole = UserRole.USER
    score: int = 0
    total_quizzes_taken: int = 0
    correct_answers: int = 0
    wrong_answers: int = 0
    quiz_history: List[QuizHistory] = []
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    image: Optional[str] = None
    instagram_id: Optional[str] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    instagram_id: Optional[str] = None
    role: Optional[UserRole] = None

class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
    image: Optional[str]
    instagram_id: Optional[str]
    role: UserRole
    score: int
    total_quizzes_taken: int
    created_at: datetime
