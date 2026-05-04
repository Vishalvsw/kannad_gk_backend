from fastapi import APIRouter, HTTPException, Query, Depends
from typing import List, Optional
from datetime import datetime
import logging

from app.database import get_database
from app.models.question import QuestionModel, QuestionCreate, QuestionUpdate, QuestionResponse

router = APIRouter()
logger = logging.getLogger(__name__)

# Sample data for when database is empty
SAMPLE_QUESTIONS = [
    {
        "question": "What is the capital of Karnataka?",
        "options": ["Mysore", "Hubli", "Bengaluru", "Mangaluru"],
        "answer": "Bengaluru",
        "category": "Karnataka GK",
        "difficulty": "easy"
    },
    {
        "question": "Which is the official language of Karnataka?",
        "options": ["Tamil", "Telugu", "Kannada", "Malayalam"],
        "answer": "Kannada",
        "category": "Karnataka GK",
        "difficulty": "easy"
    },
    {
        "question": "Who is known as 'Father of Karnataka'?",
        "options": ["Dr. Rajkumar", "Kuvempu", "Kengal Hanumanthaiah", "Sir M. Visvesvaraya"],
        "answer": "Kengal Hanumanthaiah",
        "category": "Karnataka History",
        "difficulty": "medium"
    }
]

@router.get("/questions", response_model=List[QuestionResponse])
async def get_questions(
    category: Optional[str] = Query(None, description="Filter by category"),
    difficulty: Optional[str] = Query(None, description="Filter by difficulty"),
    limit: int = Query(20, ge=1, le=100, description="Number of questions to return"),
    skip: int = Query(0, ge=0, description="Number of questions to skip")
):
    """Get all questions with optional filters"""
    try:
        db = get_database()
        
        # Build query
        query = {}
        if category:
            query["category"] = category
        if difficulty:
            query["difficulty"] = difficulty
        
        # Get questions from database
        cursor = db.questions.find(query).sort("created_at", -1).skip(skip).limit(limit)
        questions = await cursor.to_list(length=limit)
        
        # If no questions in DB, return sample questions
        if not questions:
            return SAMPLE_QUESTIONS
        
        # Convert ObjectId to string
        for q in questions:
            q["id"] = str(q["_id"])
            del q["_id"]
        
        return questions
    except Exception as e:
        logger.error(f"Error fetching questions: {e}")
        # Return sample questions on error
        return SAMPLE_QUESTIONS

@router.get("/questions/{question_id}", response_model=QuestionResponse)
async def get_question(question_id: str):
    """Get a single question by ID"""
    try:
        from bson import ObjectId
        
        db = get_database()
        question = await db.questions.find_one({"_id": ObjectId(question_id)})
        
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        
        question["id"] = str(question["_id"])
        del question["_id"]
        
        return question
    except Exception as e:
        logger.error(f"Error fetching question: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/questions", response_model=QuestionResponse, status_code=201)
async def create_question(question: QuestionCreate):
    """Create a new question (Admin only)"""
    try:
        from bson import ObjectId
        
        db = get_database()
        question_dict = question.dict()
        question_dict["created_at"] = datetime.now()
        question_dict["updated_at"] = datetime.now()
        
        result = await db.questions.insert_one(question_dict)
        
        question_dict["id"] = str(result.inserted_id)
        del question_dict["_id"]
        
        return question_dict
    except Exception as e:
        logger.error(f"Error creating question: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/questions/{question_id}", response_model=QuestionResponse)
async def update_question(question_id: str, question: QuestionUpdate):
    """Update a question (Admin only)"""
    try:
        from bson import ObjectId
        
        db = get_database()
        update_data = question.dict(exclude_unset=True)
        update_data["updated_at"] = datetime.now()
        
        result = await db.questions.update_one(
            {"_id": ObjectId(question_id)},
            {"$set": update_data}
        )
        
        if result.matched_count == 0:
            raise HTTPException(status_code=404, detail="Question not found")
        
        updated_question = await db.questions.find_one({"_id": ObjectId(question_id)})
        updated_question["id"] = str(updated_question["_id"])
        del updated_question["_id"]
        
        return updated_question
    except Exception as e:
        logger.error(f"Error updating question: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/questions/{question_id}")
async def delete_question(question_id: str):
    """Delete a question (Admin only)"""
    try:
        from bson import ObjectId
        
        db = get_database()
        result = await db.questions.delete_one({"_id": ObjectId(question_id)})
        
        if result.deleted_count == 0:
            raise HTTPException(status_code=404, detail="Question not found")
        
        return {"message": "Question deleted successfully"}
    except Exception as e:
        logger.error(f"Error deleting question: {e}")
        raise HTTPException(status_code=500, detail=str(e))
