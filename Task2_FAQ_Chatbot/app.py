# College FAQ Chatbot - Flask Backend
# Serves the chatbot web interface and exposes the /chat API endpoint
# powered by NLTK preprocessing, TF-IDF vectorization, and Cosine Similarity.

import os
from flask import Flask, jsonify, render_template, request
from nlp import FAQChatbotEngine

app = Flask(__name__)

# Path to the editable FAQ dataset JSON file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FAQ_DATA_PATH = os.path.join(BASE_DIR, "faq_data.json")

# Initialize the NLP chatbot engine once when the server starts
chatbot_engine = FAQChatbotEngine(FAQ_DATA_PATH)

# Sample questions shown as quick-click chips in the UI
SAMPLE_QUESTIONS = [
    "Who is the principal?",
    "What courses are available?",
    "How can I apply for admission?",
    "Is hostel accommodation available?",
    "What are the library timings?",
    "Are scholarships available?",
]


@app.route("/")
def index():
    """Render the main College FAQ Chatbot page."""
    return render_template("index.html", sample_questions=SAMPLE_QUESTIONS)


@app.route("/chat", methods=["POST"])
def chat():
    """Receive a user question in JSON and return the matched FAQ answer."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid request. Please send JSON data."}), 400

    user_message = str(data.get("message", "")).strip()
    if not user_message:
        return jsonify({"error": "Please enter a question."}), 400

    # Match the user's question against the FAQ dataset
    result = chatbot_engine.get_response(user_message)
    return jsonify(result), 200


if __name__ == "__main__":
    # Start the Flask development server
    app.run(debug=True)
