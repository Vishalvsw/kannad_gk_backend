from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"

class QuestionModel(BaseModel):
    id: Optional[str] = None
    question: str
    options: List[str] = Field(..., min_items=4, max_items=4)
    answer: str
    category: str = "General"
    difficulty: Difficulty = Difficulty.MEDIUM
    explanation: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class QuestionCreate(BaseModel):
    question: str
    options: List[str]
    answer: str
    category: str = "General"
    difficulty: Difficulty = Difficulty.MEDIUM
    explanation: Optional[str] = None

class QuestionUpdate(BaseModel):
    question: Optional[str] = None
    options: Optional[List[str]] = None
    answer: Optional[str] = None
    category: Optional[str] = None
    difficulty: Optional[Difficulty] = None
    explanation: Optional[str] = None

class QuestionResponse(BaseModel):
    id: str
    question: str
    options: List[str]
    category: str
    difficulty: Difficulty
    explanation: Optional[str]
