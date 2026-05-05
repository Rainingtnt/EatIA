from flask import Flask, request, jsonify
from flask_cors import CORS
from ai_engine import chat_step

# ─── Flask API Setup ────────────────────────────────────────────────────────

app = Flask(__name__)
CORS(app)

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_message = data.get("message", "")

    bot_reply = chat_step("default", user_message)

    return jsonify({"reply": bot_reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)