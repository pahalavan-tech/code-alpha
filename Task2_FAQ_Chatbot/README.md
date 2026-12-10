# Task 2: College FAQ Chatbot Using NLP and Machine Learning

A beginner-friendly interactive FAQ chatbot built for the **CodeAlpha Artificial Intelligence Internship** using **Python, Flask, NLTK, scikit-learn (TF-IDF + Cosine Similarity), HTML, CSS, and JavaScript**.

## Features

- **32 College FAQ Entries** stored in an easily editable `faq_data.json` file (with clear placeholders for institution-specific details).
- **NLP Preprocessing Pipeline (`nlp.py`)**:
  - Lowercasing and punctuation removal
  - Word tokenization using **NLTK** (`word_tokenize`)
  - English stopword removal (`nltk.corpus.stopwords`)
  - WordNet lemmatization (`WordNetLemmatizer`)
  - Minor typo correction using Python's `difflib.get_close_matches`
- **TF-IDF & Cosine Similarity Matching**:
  - Converts FAQ questions and user queries into TF-IDF vectors (`TfidfVectorizer`)
  - Computes cosine similarity to find the closest FAQ question
  - Uses a similarity threshold (`0.28`) so unrelated questions return:
    `"Sorry, I couldn't understand your question. Please ask another college-related question."`
- **Modern Chat UI**:
  - Welcome message on page load
  - Distinct user and bot chat bubbles
  - Quick-question suggestion chips
  - Enter key support, Send button, Clear Chat button, and auto-scroll
  - Responsive layout for desktop and mobile screens

## Project Structure

```text
CodeAlpha_AI_Internship/
└── Task2_FAQ_Chatbot/
    ├── app.py
    ├── faq_data.json
    ├── nlp.py
    ├── requirements.txt
    ├── README.md
    ├── templates/
    │   └── index.html
    └── static/
        ├── style.css
        └── script.js
```

## How to Run in VS Code

1. **Open the project folder in terminal:**
   ```powershell
   cd "d:\Code Alpha Project\CodeAlpha_AI_Internship\Task2_FAQ_Chatbot"
   ```

2. **Install required packages:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Download NLTK data (automatic on first run, or run manually):**
   ```powershell
   python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords'); nltk.download('wordnet')"
   ```

4. **Start the Flask server:**
   ```powershell
   python app.py
   ```

5. **Open in your browser:**
   Visit `http://127.0.0.1:5000`

## Customizing College Details

Open `faq_data.json` and replace bracketed placeholders such as `[Principal Name]`, `[College Name]`, `[College Full Address, City, State, PIN Code]`, and `[Official College Website URL]` with your actual college information. Restart `python app.py` to reload updated answers.
