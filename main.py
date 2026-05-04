from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import uvicorn
import logging
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Import database connection
from app.database import connect_to_mongo, close_mongo_connection

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    # Startup
    logger.info("Starting up...")
    await connect_to_mongo()
    logger.info("Connected to MongoDB")
    yield
    # Shutdown
    logger.info("Shutting down...")
    await close_mongo_connection()
    logger.info("Closed MongoDB connection")

# Create FastAPI app
app = FastAPI(
    title=os.getenv("APP_NAME", "GK Quiz Platform API"),
    version=os.getenv("APP_VERSION", "2.0.0"),
    description="Backend API for GK Quiz Platform - Serving 62k+ Instagram followers",
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from app.api import questions, users, leaderboard, admin, analytics, quiz

# Register routers
app.include_router(questions.router, prefix="/api", tags=["Questions"])
app.include_router(users.router, prefix="/api", tags=["Users"])
app.include_router(leaderboard.router, prefix="/api", tags=["Leaderboard"])
app.include_router(admin.router, prefix="/api/admin", tags=["Admin"])
app.include_router(analytics.router, prefix="/api", tags=["Analytics"])
app.include_router(quiz.router, prefix="/api", tags=["Quiz"])

# Root endpoint
@app.get("/")
async def root():
    return {
        "message": f"Welcome to {os.getenv('APP_NAME', 'GK Quiz Platform API')}",
        "version": os.getenv("APP_VERSION", "2.0.0"),
        "status": "running",
        "instagram_followers": "62,000+",
        "docs": "/api/docs"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": __import__('datetime').datetime.now().isoformat()
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", 8000)),
        reload=os.getenv("DEBUG", "True").lower() == "true",
        workers=int(os.getenv("WORKERS", 1))
    )
