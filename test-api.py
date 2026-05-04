import requests
import json

# Test backend API
print("Testing Backend API...")
try:
    response = requests.get("http://localhost:8000/")
    print(f"✅ Backend is running: {response.json()}")
except:
    print("❌ Backend is not running. Start it with: cd backend && uvicorn main:app --reload")

print("\nTesting Questions API...")
try:
    response = requests.get("http://localhost:8000/api/questions")
    questions = response.json()
    print(f"✅ Found {len(questions)} questions")
except:
    print("❌ Questions API failed")

print("\nTesting Leaderboard API...")
try:
    response = requests.get("http://localhost:8000/api/leaderboard")
    leaderboard = response.json()
    print(f"✅ Leaderboard has {len(leaderboard)} users")
except:
    print("❌ Leaderboard API failed")
