from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
import logging
from datetime import datetime

from app.database import get_database
from app.models.user import UserCreate, UserUpdate, UserResponse

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/users", response_model=UserResponse, status_code=201)
async def create_user(user: UserCreate):
    """Create a new user"""
    try:
        db = get_database()
        
        # Check if user already exists
        existing = await db.users.find_one({"email": user.email})
        if existing:
            existing["id"] = str(existing["_id"])
            del existing["_id"]
            return existing
        
        # Create new user
        user_dict = user.dict()
        user_dict["role"] = "user"
        user_dict["score"] = 0
        user_dict["total_quizzes_taken"] = 0
        user_dict["correct_answers"] = 0
        user_dict["wrong_answers"] = 0
        user_dict["quiz_history"] = []
        user_dict["created_at"] = datetime.now()
        user_dict["updated_at"] = datetime.now()
        
        result = await db.users.insert_one(user_dict)
        
        user_dict["id"] = str(result.inserted_id)
        del user_dict["_id"]
        
        return user_dict
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/users/{email}", response_model=UserResponse)
async def get_user(email: str):
    """Get user by email"""
    try:
        db = get_database()
        user = await db.users.find_one({"email": email})
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user["id"] = str(user["_id"])
        del user["_id"]
        
        return user
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/users/{email}", response_model=UserResponse)
async def update_user(email: str, user_update: UserUpdate):
    """Update user information"""
    try:
        db = get_database()
        update_data = user_update.dict(exclude_unset=True)
        update_data["updated_at"] = datetime.now()
        
        result = await db.users.update_one(
            {"email": email},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="User not found")
        
        updated_user = await db.users.find_one({"email": email})
        updated_user["id"] = str(updated_user["_id"])
        del updated_user["_id"]
        
        return updated_user
    except Exception as e:
        logger.error(f"Error updating user: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/users/{email}/instagram")
async def update_instagram(email: str, instagram_id: str):
    """Update user's Instagram ID"""
    try:
        db = get_database()
        result = await db.users.update_one(
            {"email": email},
            {"$set": {
                "instagram_id": instagram_id,
                "instagram_verified": True,
                "updated_at": datetime.now()
            }}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {"message": "Instagram ID updated successfully", "instagram_id": instagram_id}
    except Exception as e:
        logger.error(f"Error updating Instagram: {e}")
        raise HTTPException(status_code=500, detail=str(e))
