#!/bin/bash

echo "🚀 Starting GK Quiz Platform Backend..."

# Activate virtual environment
source venv/bin/activate

# Start MongoDB if not running (optional)
# sudo systemctl start mongod

# Start Redis if not running (optional)
# sudo systemctl start redis

# Run the application
uvicorn main:app --reload --host 0.0.0.0 --port 8000
