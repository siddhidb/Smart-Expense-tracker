"""Quick test script to validate chatbot answers with live user data."""
import requests
import json

BASE_URL = "http://127.0.0.1:5000"

# Test questions about live dashboard data
questions = [
    "Which category spends more?",
    "How much is Food spending?",
    "How many amount is seen in Other?",
    "What are my suggested spending amounts?",
    "Show me recent documents",
    "Which file defines the /api/extract endpoint?",
]

def test_chat(question: str, cookies: dict):
    """Send a question to /api/chat and print the answer."""
    url = f"{BASE_URL}/api/chat"
    payload = {"question": question, "history": []}
    resp = requests.post(url, json=payload, cookies=cookies, timeout=30)
    if resp.status_code == 200:
        data = resp.json()
        answer = data.get("answer", "(no answer)")
        print(f"\nQ: {question}")
        print(f"A: {answer}")
    else:
        print(f"\nQ: {question}")
        print(f"ERROR {resp.status_code}: {resp.text}")

def main():
    # Login first to get session cookie
    print("Logging in as existing user PRIYANSHI...")
    login_resp = requests.post(
        f"{BASE_URL}/login",
        data={"username": "PRIYANSHI", "password": "PRIYANSHI"},  # adjust if different
        allow_redirects=False
    )
    if login_resp.status_code not in (200, 302):
        print(f"Login failed: {login_resp.status_code}")
        return
    cookies = login_resp.cookies.get_dict()
    
    print("\n" + "="*60)
    print("Testing chatbot with live dashboard data questions")
    print("="*60)
    
    for q in questions:
        test_chat(q, cookies)
    
    print("\n" + "="*60)
    print("All tests complete. Check answers above.")
    print("="*60)

if __name__ == "__main__":
    main()
