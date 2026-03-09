# ============================================================
# Flask Backend – Quotes Recommendation Chatbot
# ============================================================
# Serves the frontend and proxies chat messages to the Rasa
# REST API running on localhost:5005.

import os
import requests
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS

# ---- App Configuration ----
app = Flask(__name__)
CORS(app)

# Rasa server REST webhook endpoint
RASA_API_URL = os.environ.get(
    "RASA_API_URL",
    "http://localhost:5005/webhooks/rest/webhook"
)


# ---- Routes ----

@app.route("/")
def index():
    """Serve the main chat interface."""
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    """
    Receive a user message, forward it to the Rasa server,
    and return the bot's response.

    Request JSON:  { "message": "I need motivation" }
    Response JSON: { "response": "Here is a motivational quote..." }
    """
    data = request.get_json()
    user_message = data.get("message", "")

    if not user_message.strip():
        return jsonify({"response": "Please type a message."})

    try:
        # Forward the message to Rasa
        rasa_response = requests.post(
            RASA_API_URL,
            json={"sender": "user", "message": user_message},
            timeout=30,
        )
        rasa_response.raise_for_status()
        rasa_data = rasa_response.json()

        # Rasa returns a list of response objects; combine their text
        if rasa_data:
            bot_replies = [
                msg.get("text", "")
                for msg in rasa_data
                if msg.get("text")
            ]
            bot_message = "\n\n".join(bot_replies) if bot_replies else "I'm not sure how to respond to that. Try asking for a quote!"
        else:
            bot_message = "I'm not sure how to respond to that. Try asking for a quote!"

    except requests.exceptions.ConnectionError:
        bot_message = "⚠️ Could not connect to the Rasa server. Please make sure it is running on port 5005."
    except requests.exceptions.Timeout:
        bot_message = "⚠️ The Rasa server took too long to respond. Please try again."
    except Exception as e:
        bot_message = f"⚠️ An error occurred: {str(e)}"

    return jsonify({"response": bot_message})


# ---- Entry Point ----
if __name__ == "__main__":
    print("🚀 Flask server starting on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)
