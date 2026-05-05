import json

from config import SYSTEM_PROMPT, RESTAURANT_NAME
from database import init_db
from ai_engine import chat_step, get_session

def main():
    init_db()
    print(f"--- EatAI {RESTAURANT_NAME} ready ---")
    print("Commands: /exit to quit, /reset to clear history\n")

    session_id = input("Enter user ID (or press Enter for default): ").strip() or "default"
    session = get_session(session_id)
    
    while True:
        user_input = input(f"[{session_id}] You: ").strip()
        if not user_input: 
            continue
        if user_input.lower() == "/exit": 
            break
        
        if user_input.lower() == "/reset":
            session["cart"].clear()
            session["history"].clear()
            session["history"].append({"role": "system", "content": SYSTEM_PROMPT})
            print("Session has been reset.\n")
            continue

        if user_input.lower() == "/print":
            print("\n--- Conversation History ---")
            print(json.dumps(session, indent=2, ensure_ascii=False, default=str))
            continue

        if user_input.lower() == "/switch":
            new_id = input("Enter new user ID: ").strip()
            if new_id:
                session_id = new_id
                session = get_session(user_id=session_id)
                print(f"Switched to user ID: {session_id}\n")
            else:
                print("Invalid user ID.\n")
            continue

        response = chat_step(user_id=session_id, user_input=user_input)
        print(f"\nAssistant: {response}\n")

if __name__ == "__main__":
    main()
