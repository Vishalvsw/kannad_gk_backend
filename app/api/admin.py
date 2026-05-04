from fastapi import APIRouter, HTTPException, Depends
from typing import List
import logging
from datetime import datetime

from app.database import get_database

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/stats")
async def get_admin_stats():
    """Get admin dashboard statistics"""
    try:
        db = get_database()
        
        # Get counts
        total_users = await db.users.count_documents({})
        total_questions = await db.questions.count_documents({})
        total_quizzes = await db.quiz_attempts.count_documents({})
        
        # Get daily active users (last 24 hours)
        from datetime import timedelta
        yesterday = datetime.now() - timedelta(days=1)
        daily_active = await db.quiz_attempts.count_documents({
            "completed_at": {"$gte": yesterday}
        })
        
        # Get top performers
        cursor = db.users.find().sort("score", -1).limit(10)
        top_users = []
        async for user in cursor:
            top_users.append({
                "name": user.get("name"),
                "email": user.get("email"),
                "score": user.get("score", 0),
                "quizzes": user.get("total_quizzes_taken", 0)
            })
        
        return {
            "total_users": total_users,
            "total_questions": total_questions,
            "total_quizzes_taken": total_quizzes,
            "daily_active_users": daily_active,
            "top_users": top_users,
            "last_updated": datetime.now().isoformat()
        }
    except Exception as e:
        logger.error(f"Error fetching admin stats: {e}")
        return {
            "total_users": 0,
            "total_questions": 0,
            "total_quizzes_taken": 0,
            "daily_active_users": 0,
            "top_users": [],
            "error": str(e)
        }

@router.get("/users")
async def get_all_users(limit: int = 100):
    """Get all users (Admin only)"""
    try:
        db = get_database()
        
        cursor = db.users.find().sort("created_at", -1).limit(limit)
        users = []
        async for user in cursor:
            users.append({
                "id": str(user["_id"]),
                "name": user.get("name"),
                "email": user.get("email"),
                "image": user.get("image"),
                "role": user.get("role", "user"),
                "score": user.get("score", 0),
                "total_quizzes_taken": user.get("total_quizzes_taken", 0),
                "instagram_id": user.get("instagram_id", ""),
                "created_at": user.get("created_at").isoformat() if user.get("created_at") else None
            })
        
        return users
    except Exception as e:
        logger.error(f"Error fetching users: {e}")
        return []
