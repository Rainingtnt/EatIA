import json
import ollama
from tools import TOOLS, AVAILABLE_FUNCTIONS, SESSION_AWARE_FUNCTIONS
from config import SYSTEM_PROMPT, MODEL, MAX_HISTORY, MAX_TOOLS_CALLS

# ─── Session Management ────────────────────────────────────────────────────────

sessions = {}

def get_session(user_id: str):
    if user_id not in sessions:
        sessions[user_id] = {
            "cart": [],
            "history": [{"role": "system", "content": SYSTEM_PROMPT}]
        }
    return sessions[user_id]

# ─── Trim History ───────────────────────────────────

def trim_history(session_history: list):
    systeme = session_history[0]
    recent = session_history[1:]

    if len(recent) <= MAX_HISTORY:
        return

    trimmed = recent[-MAX_HISTORY:]

    while trimmed and trimmed[0]["role"] == "tool":
        trimmed = trimmed[1:]

    session_history.clear()
    session_history.append(systeme)
    session_history.extend(trimmed)
    print("--- Message history trimmed ---")

# ─── Conversation loop ───────────────────────────────────────────────────

def chat_step(user_id: str, user_input: str):
    session = get_session(user_id)

    trim_history(session["history"])
    session["history"].append({"role": "user", "content": user_input})
    
    for _ in range(MAX_TOOLS_CALLS):
        try:
            response = ollama.chat(model=MODEL, messages=session["history"], tools=TOOLS)
        except Exception as e:
            return f"Error occurred: {str(e)}"
        
        session["history"].append(response.message)
        
        if not response.message.tool_calls:
            return response.message.content

        for call in response.message.tool_calls:
            fn_name = call.function.name
            fn_args = call.function.arguments
            print(f"→ {fn_name}({fn_args})")

            if fn_name not in AVAILABLE_FUNCTIONS:
                result = {"status": "error", "message": f"Unknown tool: {fn_name}"}
            else:
                try:
                    if fn_name in SESSION_AWARE_FUNCTIONS:
                        result = AVAILABLE_FUNCTIONS[fn_name](session=session, **fn_args)
                    else:
                        result = AVAILABLE_FUNCTIONS[fn_name](**fn_args)
                except TypeError as e:
                    result = {"status": "error", "message": f"Invalid arguments for {fn_name}: {str(e)}"}
                except Exception as e:
                    result = {"status": "error", "message": f"Tool {fn_name} crashed: {str(e)}"}

            print(f"  ← {result}")
            session["history"].append({
                "role": "tool",
                "tool_name": fn_name,
                "content": json.dumps(result, ensure_ascii=False)
            })
    
    return "Max tool calls reached. Please try again."