# Task 1: Language Translation Tool

A beginner-friendly web application built for the **CodeAlpha Artificial Intelligence Internship** using **HTML, CSS, JavaScript, Python Flask**, and the **Google Translate API**.

## Features

- Translate text across **8 supported languages**:
  - English (`en`)
  - Tamil (`ta`)
  - Hindi (`hi`)
  - French (`fr`)
  - German (`de`)
  - Spanish (`es`)
  - Japanese (`ja`)
  - Chinese (`zh-CN`)
- **Swap Languages** button to quickly reverse source and target languages (and swap existing output back into input).
- **Copy Translation** button to copy the translated result to the clipboard.
- **Clear** button to reset the input, output, and messages.
- **Input validation** to prevent empty requests and display helpful error messages.
- **Loading indicator** while waiting for the API response.
- **Responsive design** that works cleanly on both desktop and mobile screens.

## Project Structure

```text
CodeAlpha_AI_Internship/
└── Task1_Language_Translation_Tool/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── .env.example
    ├── templates/
    │   └── index.html
    └── static/
        ├── style.css
        └── script.js
```

## How to Run Locally

1. **Navigate to the project folder:**
   ```bash
   cd CodeAlpha_AI_Internship/Task1_Language_Translation_Tool
   ```

2. **(Optional) Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **(Optional) Configure environment variables:**
   The app works immediately without an API key. If you want to use an official Google Cloud Translation API key, copy `.env.example` to `.env` and add your key:
   ```bash
   copy .env.example .env
   ```

5. **Run the Flask application:**
   ```bash
   python app.py
   ```

6. **Open in your browser:**
   Visit `http://127.0.0.1:5000`

## How the Translation Works

1. The user enters text and selects a source and target language in `templates/index.html`.
2. `static/script.js` validates the input and sends a `POST /translate` JSON request to the Flask backend using `fetch()`.
3. `app.py` receives the request, validates the text and language codes, and calls the Google Translate API via Python's `requests` library.
4. The API returns the translated text in JSON format, which Flask sends back to the frontend to display in the output box.
