import os
import logging
from typing import Optional, List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)

# Check if we should use mock database
USE_MOCK_DB = os.getenv("USE_MOCK_DB", "True").lower() == "true"

# Mock data for when MongoDB is not available
MOCK_USERS = [
    {
        "_id": "1",
        "name": "Admin User",
        "email": "admin@example.com",
        "image": "https://ui-avatars.com/api/?name=Admin&background=8B5CF6&color=fff&size=100",
        "role": "admin",
        "score": 0,
        "total_quizzes_taken": 0,
        "instagram_id": "",
        "created_at": datetime.now()
    },
    {
        "_id": "2",
        "name": "Raju Kumar",
        "email": "raju@example.com",
        "image": "https://ui-avatars.com/api/?name=Raju+Kumar&background=3B82F6&color=fff&size=100",
        "role": "user",
        "score": 85,
        "total_quizzes_taken": 12,
        "instagram_id": "@rajukumar",
        "created_at": datetime.now()
    },
    {
        "_id": "3",
        "name": "Priya Sharma",
        "email": "priya@example.com",
        "image": "https://ui-avatars.com/api/?name=Priya+Sharma&background=10B981&color=fff&size=100",
        "role": "user",
        "score": 92,
        "total_quizzes_taken": 15,
        "instagram_id": "@priya_sharma",
        "created_at": datetime.now()
    }
]

MOCK_QUESTIONS = [
    {
        "_id": "1",
        "question": "What is the capital of Karnataka?",
        "options": ["Mysore", "Hubli", "Bengaluru", "Mangaluru"],
        "answer": "Bengaluru",
        "category": "Karnataka GK",
        "difficulty": "easy",
        "created_at": datetime.now()
    },
    {
        "_id": "2",
        "question": "Which is the official language of Karnataka?",
        "options": ["Tamil", "Telugu", "Kannada", "Malayalam"],
        "answer": "Kannada",
        "category": "Karnataka GK",
        "difficulty": "easy",
        "created_at": datetime.now()
    },
    {
        "_id": "3",
        "question": "Who is known as 'Father of Karnataka'?",
        "options": ["Dr. Rajkumar", "Kuvempu", "Kengal Hanumanthaiah", "Sir M. Visvesvaraya"],
        "answer": "Kengal Hanumanthaiah",
        "category": "Karnataka History",
        "difficulty": "medium",
        "created_at": datetime.now()
    },
    {
        "_id": "4",
        "question": "Which is the highest waterfall in Karnataka?",
        "options": ["Jog Falls", "Shivanasamudra Falls", "Hebbe Falls", "Abbey Falls"],
        "answer": "Jog Falls",
        "category": "Karnataka Geography",
        "difficulty": "easy",
        "created_at": datetime.now()
    },
    {
        "_id": "5",
        "question": "The famous Hampi ruins are located in which district?",
        "options": ["Vijayapura", "Ballari", "Vijayanagara", "Raichur"],
        "answer": "Vijayanagara",
        "category": "Karnataka History",
        "difficulty": "medium",
        "created_at": datetime.now()
    }
]

class MockDatabase:
    """Mock database for development without MongoDB"""
    
    def __init__(self):
        self.users = MOCK_USERS.copy()
        self.questions = MOCK_QUESTIONS.copy()
        self.quiz_attempts = []
    
    async def get_collection(self, name):
        return MockCollection(getattr(self, name))
    
    async def get_user_by_email(self, email):
        for user in self.users:
            if user.get("email") == email:
                return user
        return None
    
    async def create_user(self, user_data):
        user_data["_id"] = str(len(self.users) + 1)
        self.users.append(user_data)
        return user_data
    
    async def update_user(self, email, update_data):
        for i, user in enumerate(self.users):
            if user.get("email") == email:
                self.users[i].update(update_data)
                return self.users[i]
        return None
    
    async def get_questions(self, limit=20, skip=0):
        return self.questions[skip:skip+limit]
    
    async def create_question(self, question_data):
        question_data["_id"] = str(len(self.questions) + 1)
        self.questions.append(question_data)
        return question_data
    
    async def delete_question(self, question_id):
        for i, q in enumerate(self.questions):
            if q.get("_id") == question_id:
                return self.questions.pop(i)
        return None
    
    async def get_leaderboard(self, limit=50):
        sorted_users = sorted(self.users, key=lambda x: x.get("score", 0), reverse=True)
        return sorted_users[:limit]

class MockCollection:
    def __init__(self, data):
        self.data = data
    
    async def find(self, query=None):
        return MockCursor(self.data)
    
    async def find_one(self, query):
        for item in self.data:
            match = True
            for key, value in query.items():
                if item.get(key) != value:
                    match = False
                    break
            if match:
                return item
        return None
    
    async def insert_one(self, data):
        data["_id"] = str(len(self.data) + 1)
        self.data.append(data)
        return MockInsertResult(data["_id"])
    
    async def update_one(self, query, update):
        for item in self.data:
            match = True
            for key, value in query.items():
                if item.get(key) != value:
                    match = False
                    break
            if match:
                if "$set" in update:
                    item.update(update["$set"])
                if "$inc" in update:
                    for k, v in update["$inc"].items():
                        item[k] = item.get(k, 0) + v
                return MockUpdateResult(1)
        return MockUpdateResult(0)
    
    async def delete_one(self, query):
        for i, item in enumerate(self.data):
            match = True
            for key, value in query.items():
                if item.get(key) != value:
                    match = False
                    break
            if match:
                self.data.pop(i)
                return MockDeleteResult(1)
        return MockDeleteResult(0)
    
    def sort(self, key, direction):
        self.data.sort(key=lambda x: x.get(key, 0), reverse=direction == -1)
        return self
    
    def skip(self, n):
        return MockCursor(self.data[n:])
    
    def limit(self, n):
        return MockCursor(self.data[:n])

class MockCursor:
    def __init__(self, data):
        self.data = data
        self.index = 0
    
    async def to_list(self, length=None):
        if length:
            return self.data[:length]
        return self.data
    
    def __aiter__(self):
        return self
    
    async def __anext__(self):
        if self.index >= len(self.data):
            raise StopAsyncIteration
        result = self.data[self.index]
        self.index += 1
        return result

class MockInsertResult:
    def __init__(self, id):
        self.inserted_id = id

class MockUpdateResult:
    def __init__(self, count):
        self.matched_count = count
        self.modified_count = count

class MockDeleteResult:
    def __init__(self, count):
        self.deleted_count = count

# Global database instance
mongodb = MockDatabase() if USE_MOCK_DB else None

async def connect_to_mongo():
    """Connect to MongoDB or use mock database"""
    global mongodb
    if USE_MOCK_DB:
        logger.info("✅ Using MOCK database (MongoDB not required)")
        mongodb = MockDatabase()
    else:
        try:
            from motor.motor_asyncio import AsyncIOMotorClient
            MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
            client = AsyncIOMotorClient(MONGODB_URL)
            await client.admin.command('ping')
            mongodb = client[os.getenv("MONGODB_DB", "gk_quiz_db")]
            logger.info("✅ Connected to MongoDB")
        except Exception as e:
            logger.warning(f"⚠️ Could not connect to MongoDB: {e}")
            logger.info("✅ Falling back to MOCK database")
            mongodb = MockDatabase()

async def close_mongo_connection():
    """Close MongoDB connection"""
    global mongodb
    if not USE_MOCK_DB and mongodb:
        mongodb.close()
    logger.info("Closed database connection")

def get_database():
    """Get database instance (mock or real)"""
    return mongodb
