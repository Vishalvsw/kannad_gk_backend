from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Optional
from datetime import datetime
import logging

from app.database import get_database
from app.models.quiz_attempt import QuizAttemptCreate, QuizAttemptResponse

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/quiz/attempt")
async def save_quiz_attempt(attempt: QuizAttemptCreate, background_tasks: BackgroundTasks):
    """Save a quiz attempt and update user statistics"""
    try:
        db = get_database()
        
        # Save quiz attempt
        attempt_dict = attempt.dict()
        attempt_dict["completed_at"] = datetime.now()
        result = await db.quiz_attempts.insert_one(attempt_dict)
        
        # Update user statistics in background
        background_tasks.add_task(update_user_stats, attempt.user_email, attempt.score, attempt.questions_count)
        
        return {
            "message": "Quiz attempt saved successfully",
            "attempt_id": str(result.inserted_id)
        }
    except Exception as e:
        logger.error(f"Error saving quiz attempt: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def update_user_stats(email: str, score: int, total_questions: int):
    """Update user statistics after quiz"""
    try:
        db = get_database()
        
        user = await db.users.find_one({"email": email})
        if user:
            # Update user stats
            current_score = user.get("score", 0)
            new_score = max(current_score, score)
            
            await db.users.update_one(
                {"email": email},
                {
                    "$set": {
                        "score": new_score,
                        "updated_at": datetime.now()
                    },
                    "$inc": {
                        "total_quizzes_taken": 1,
                        "correct_answers": score,
                        "wrong_answers": total_questions - score
                    }
                }
            )
    except Exception as e:
        logger.error(f"Error updating user stats: {e}")

@router.get("/quiz/history/{email}")
async def get_quiz_history(email: str, limit: int = 10):
    """Get quiz history for a user"""
    try:
        db = get_database()
        
        cursor = db.quiz_attempts.find({"user_email": email}).sort("completed_at", -1).limit(limit)
        attempts = await cursor.to_list(length=limit)
        
        # Format response
        history = []
        for attempt in attempts:
            history.append({
                "id": str(attempt["_id"]),
                "score": attempt.get("score"),
                "total_questions": attempt.get("questions_count"),
                "percentage": attempt.get("percentage"),
                "completed_at": attempt.get("completed_at").isoformat() if attempt.get("completed_at") else None
            })
        
        return history
    except Exception as e:
        logger.error(f"Error fetching quiz history: {e}")
        return []
