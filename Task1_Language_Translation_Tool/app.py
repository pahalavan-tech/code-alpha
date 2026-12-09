# Language Translation Tool - Flask Backend
# This backend serves the web page and handles translation requests
# by communicating with the Google Translate API.

import os
import requests
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

# Load environment variables from a .env file if one exists.
# This keeps API credentials out of the source code.
load_dotenv()

app = Flask(__name__)

# Dictionary of supported languages: { language_code: Display Name }
SUPPORTED_LANGUAGES = {
    "en": "English",
    "ta": "Tamil",
    "hi": "Hindi",
    "fr": "French",
    "de": "German",
    "es": "Spanish",
    "ja": "Japanese",
    "zh-CN": "Chinese",
}

# Google Cloud Translation v2 endpoint (used when GOOGLE_TRANSLATE_API_KEY is set)
GOOGLE_CLOUD_TRANSLATE_URL = "https://translation.googleapis.com/language/translate/v2"

# Free Google Translate endpoint (used when no paid API key is configured)
GOOGLE_TRANSLATE_URL = "https://translate.googleapis.com/translate_a/single"

# Optional API key loaded from .env (never exposed to the frontend)
GOOGLE_TRANSLATE_API_KEY = os.getenv("GOOGLE_TRANSLATE_API_KEY", "").strip()


def call_translation_api(text, source_lang, target_lang):
    """Send text to the translation API and return the translated string."""
    if GOOGLE_TRANSLATE_API_KEY:
        # Official Google Cloud Translation API v2 request
        response = requests.post(
            GOOGLE_CLOUD_TRANSLATE_URL,
            params={"key": GOOGLE_TRANSLATE_API_KEY},
            json={
                "q": text,
                "source": source_lang,
                "target": target_lang,
                "format": "text",
            },
            timeout=10,
        )
        response.raise_for_status()
        api_data = response.json()
        translations = api_data.get("data", {}).get("translations", [])
        if not translations:
            return ""
        return translations[0].get("translatedText", "").strip()

    # Standard free Google Translate request (no API key required)
    params = {
        "client": "gtx",
        "sl": source_lang,
        "tl": target_lang,
        "dt": "t",
        "q": text,
    }
    response = requests.get(GOOGLE_TRANSLATE_URL, params=params, timeout=10)
    response.raise_for_status()
    api_data = response.json()

    # Combine translated text segments returned by the API
    if not isinstance(api_data, list) or not api_data or not api_data[0]:
        return ""
    translated_parts = [part[0] for part in api_data[0] if part and part[0]]
    return "".join(translated_parts).strip()


@app.route("/")
def index():
    """Render the main Language Translation Tool page."""
    return render_template("index.html", languages=SUPPORTED_LANGUAGES)


@app.route("/translate", methods=["POST"])
def translate_text():
    """Receive text and language choices from the frontend and return the translation."""
    # Read JSON data sent by JavaScript fetch()
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Invalid request. Please send JSON data."}), 400

    text = str(data.get("text", "")).strip()
    source_lang = str(data.get("source_lang", "")).strip()
    target_lang = str(data.get("target_lang", "")).strip()

    # Validate that the user entered non-empty text
    if not text:
        return jsonify({"error": "Please enter some text to translate."}), 400

    if len(text) > 500:
        return jsonify({
            "error": "Text is too long. Please enter 500 characters or fewer."
        }), 400

    # Validate selected languages
    if source_lang not in SUPPORTED_LANGUAGES or target_lang not in SUPPORTED_LANGUAGES:
        return jsonify({"error": "Unsupported source or target language selected."}), 400

    if source_lang == target_lang:
        return jsonify({"error": "Source and target languages must be different."}), 400

    try:
        translated_text = call_translation_api(text, source_lang, target_lang)
        if not translated_text:
            return jsonify({"error": "No translation was returned by the API."}), 502

        return jsonify({
            "translated_text": translated_text,
            "source_lang": source_lang,
            "target_lang": target_lang,
        }), 200

    except requests.exceptions.Timeout:
        return jsonify({
            "error": "The translation request timed out. Please try again."
        }), 504
    except requests.exceptions.ConnectionError:
        return jsonify({
            "error": "Unable to connect to the translation service. Check your internet connection."
        }), 502
    except requests.exceptions.RequestException as exc:
        return jsonify({
            "error": f"Translation request error: {str(exc)}"
        }), 502
    except ValueError:
        return jsonify({
            "error": "Received an invalid response from the translation service."
        }), 502


if __name__ == "__main__":
    # Start the Flask development server
    app.run(debug=True)
