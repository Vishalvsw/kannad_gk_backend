import asyncio
import httpx
import json

async def add_questions():
    questions = [
        {
            "question": "Which river is known as 'Dakshina Ganga'?",
            "options": ["Kaveri", "Tungabhadra", "Krishna", "Godavari"],
            "answer": "Kaveri",
            "category": "Karnataka Geography",
            "difficulty": "easy"
        },
        {
            "question": "Who wrote the Kannada epic 'Manku Thimmana Kagga'?",
            "options": ["Kuvempu", "D.V. Gundappa", "Shivaram Karanth", "Bendre"],
            "answer": "D.V. Gundappa",
            "category": "Kannada Literature",
            "difficulty": "medium"
        },
        {
            "question": "Which district is known as 'Sugar Bowl of Karnataka'?",
            "options": ["Belagavi", "Bagalkot", "Mandya", "Shivamogga"],
            "answer": "Mandya",
            "category": "Karnataka Economy",
            "difficulty": "medium"
        }
    ]
    
    async with httpx.AsyncClient() as client:
        for q in questions:
            response = await client.post("http://localhost:8000/api/questions", json=q)
            if response.status_code == 201:
                print(f"✅ Added: {q['question'][:50]}...")
            else:
                print(f"❌ Failed: {q['question'][:50]}...")

if __name__ == "__main__":
    asyncio.run(add_questions())
