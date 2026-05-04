from fastapi import APIRouter, Query
from typing import List
import logging

from app.database import get_database

router = APIRouter()
logger = logging.getLogger(__name__)

SAMPLE_LEADERBOARD = [
    {
        "id": "1",
        "name": "Priya Sharma",
        "email": "priya@example.com",
        "image": "https://ui-avatars.com/api/?name=Priya+Sharma&background=10B981&color=fff&size=100",
        "score": 92,
        "total_quizzes_taken": 15,
        "instagram_id": "@priya_sharma"
    },
    {
        "id": "2",
        "name": "Raju Kumar",
        "email": "raju@example.com",
        "image": "https://ui-avatars.com/api/?name=Raju+Kumar&background=3B82F6&color=fff&size=100",
        "score": 85,
        "total_quizzes_taken": 12,
        "instagram_id": "@rajukumar"
    },
    {
        "id": "3",
        "name": "Anil Priya",
        "email": "anil@example.com",
        "image": "https://ui-avatars.com/api/?name=Anil+Priya&background=8B5CF6&color=fff&size=100",
        "score": 78,
        "total_quizzes_taken": 10,
        "instagram_id": "@anil_priya"
    }
]

@router.get("/leaderboard")
async def get_leaderboard(limit: int = Query(50, ge=1, le=100)):
    """Get top users by score"""
    try:
        db = get_database()
        
        # Get users sorted by score
        cursor = db.users.find().sort("score", -1).limit(limit)
        users = await cursor.to_list(length=limit)
        
        # Format response
        leaderboard = []
        for user in users:
            leaderboard.append({
                "id": str(user["_id"]),
                "name": user.get("name"),
                "email": user.get("email"),
                "image": user.get("image"),
                "score": user.get("score", 0),
                "total_quizzes_taken": user.get("total_quizzes_taken", 0),
                "instagram_id": user.get("instagram_id", "")
            })
        
        # If no users in DB, return sample data
        if not leaderboard:
            return SAMPLE_LEADERBOARD
        
        return leaderboard
    except Exception as e:
        logger.error(f"Error fetching leaderboard: {e}")
        return SAMPLE_LEADERBOARD
