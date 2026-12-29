import os
from flask import Flask, jsonify, render_template, request
from run_agent import create_session, ask_agent

app = Flask(__name__)

session_map: dict[str, str] = {}

@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required."}), 400

    user_name = data.get("user_name")
    user_message = data.get("message")
    if not isinstance(user_name, str) or not user_name.strip():
        return jsonify({"error": "Your name is required."}), 400
    if not isinstance(user_message, str) or not user_message.strip():
        return jsonify({"error": "A message is required."}), 400

    user_name = user_name.strip()
    user_message = user_message.strip()

    session_id = session_map.get(user_name)
    if not session_id:
        session = create_session(user_name, user_name)
        session_map[user_name] = session.id
        session_id = session.id

    reply = ask_agent(session_id=session_id, user_id=user_name, text=user_message)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))