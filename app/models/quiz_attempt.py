from pydantic import BaseModel, Field
from typing import List, Optional, Dict
from datetime import datetime

class AnswerDetail(BaseModel):
    question_id: str
    question: str
    selected_answer: str
    correct_answer: str
    is_correct: bool

class QuizAttemptModel(BaseModel):
    id: Optional[str] = None
    user_email: str
    user_name: str
    questions_count: int
    score: int
    percentage: float
    answers: List[AnswerDetail]
    started_at: datetime = Field(default_factory=datetime.now)
    completed_at: Optional[datetime] = None
    time_taken: Optional[int] = None  # in seconds

class QuizAttemptCreate(BaseModel):
    user_email: str
    user_name: str
    questions_count: int
    score: int
    percentage: float
    answers: List[AnswerDetail]

class QuizAttemptResponse(BaseModel):
    id: str
    user_email: str
    user_name: str
    score: int
    percentage: float
    completed_at: datetime
