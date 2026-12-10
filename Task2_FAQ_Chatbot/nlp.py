# NLP Engine for College FAQ Chatbot
# Performs text cleaning, tokenization, stopword removal, lemmatization,
# minor typo correction, TF-IDF vectorization, and Cosine Similarity matching.

import difflib
import json
import os
import re

import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Minimum cosine similarity required to accept a matched FAQ answer.
# Queries below this threshold receive the fallback "couldn't understand" reply.
DEFAULT_SIMILARITY_THRESHOLD = 0.28

FALLBACK_RESPONSE = (
    "Sorry, I couldn't understand your question. "
    "Please ask another college-related question."
)


def ensure_nltk_resources():
    """Ensure required NLTK corpora and tokenizers are available."""
    resources = [
        ("tokenizers/punkt", "punkt"),
        ("tokenizers/punkt_tab", "punkt_tab"),
        ("corpora/stopwords", "stopwords"),
        ("corpora/wordnet", "wordnet"),
    ]
    for resource_path, package_name in resources:
        try:
            nltk.data.find(resource_path)
        except LookupError:
            nltk.download(package_name, quiet=True)


# Ensure NLTK resources exist when the module is imported
ensure_nltk_resources()

STOP_WORDS = set(stopwords.words("english")).union({
    "tell",
    "please",
    "give",
    "know",
    "find",
    "want",
    "need",
    "say",
    "let",
    "ask",
    "could",
    "would",
    "may",
    "might",
    "must",
    "shall",
})
LEMMATIZER = WordNetLemmatizer()

# Keep question words out of stopwords only when helpful? Removing standard
# English stopwords focuses TF-IDF on content words like "principal", "hostel",
# "library", "fee", and "admission".


def clean_and_tokenize(text):
    """Clean raw text, tokenize with NLTK, remove stopwords, and lemmatize."""
    # Convert to lowercase so capitalization differences do not affect matching
    text = text.lower()
    # Replace punctuation and special characters with spaces
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    # Tokenize into individual words using NLTK
    tokens = word_tokenize(text)
    # Remove stopwords and single-character noise tokens, then lemmatize
    processed_tokens = []
    for token in tokens:
        if token not in STOP_WORDS and len(token) > 1:
            lemma = LEMMATIZER.lemmatize(token)
            processed_tokens.append(lemma)
    return processed_tokens


class FAQChatbotEngine:
    """Matches user questions against the college FAQ dataset using TF-IDF + Cosine Similarity."""

    def __init__(self, faq_path, similarity_threshold=DEFAULT_SIMILARITY_THRESHOLD):
        self.faq_path = faq_path
        self.similarity_threshold = similarity_threshold
        self.faqs = []
        self.question_texts = []
        self.question_to_faq_index = []
        self.vocabulary = set()
        self.vectorizer = TfidfVectorizer()
        self.tfidf_matrix = None

        self.load_and_index_faqs()

    def load_and_index_faqs(self):
        """Load FAQ entries from JSON and build the TF-IDF matrix."""
        if not os.path.exists(self.faq_path):
            raise FileNotFoundError(f"FAQ dataset not found at: {self.faq_path}")

        with open(self.faq_path, "r", encoding="utf-8") as file:
            self.faqs = json.load(file)

        self.question_texts = []
        self.question_to_faq_index = []
        self.vocabulary = set()

        # Index the main question and any alternate phrasings for each FAQ item
        for faq_idx, item in enumerate(self.faqs):
            phrasings = [item["question"]] + item.get("alternate_questions", [])
            for phrase in phrasings:
                tokens = clean_and_tokenize(phrase)
                if tokens:
                    self.vocabulary.update(tokens)
                    self.question_texts.append(" ".join(tokens))
                    self.question_to_faq_index.append(faq_idx)

        if not self.question_texts:
            raise ValueError("FAQ dataset contains no indexable questions.")

        self.tfidf_matrix = self.vectorizer.fit_transform(self.question_texts)

    def correct_minor_typos(self, tokens):
        """Fix small spelling mistakes by matching unknown words to FAQ vocabulary."""
        corrected = []
        vocab_list = list(self.vocabulary)
        for token in tokens:
            if token in self.vocabulary or len(token) < 4:
                corrected.append(token)
            else:
                matches = difflib.get_close_matches(token, vocab_list, n=1, cutoff=0.78)
                corrected.append(matches[0] if matches else token)
        return corrected

    def get_response(self, user_question):
        """Return the best matching FAQ answer, or the fallback message if unmatched."""
        cleaned_input = str(user_question).strip()
        if not cleaned_input:
            return {
                "matched": False,
                "answer": "Please type a question before sending.",
                "matched_question": None,
                "category": None,
                "similarity": 0.0,
            }

        tokens = clean_and_tokenize(cleaned_input)
        if not tokens:
            return {
                "matched": False,
                "answer": FALLBACK_RESPONSE,
                "matched_question": None,
                "category": None,
                "similarity": 0.0,
            }

        tokens = self.correct_minor_typos(tokens)
        in_vocab_count = sum(1 for token in tokens if token in self.vocabulary)
        if in_vocab_count == 0:
            return {
                "matched": False,
                "answer": FALLBACK_RESPONSE,
                "matched_question": None,
                "category": None,
                "similarity": 0.0,
            }

        # Scale cosine similarity by the fraction of query words found in FAQ vocabulary
        # so queries packed with unrelated words do not match on a single stray word.
        vocab_coverage = in_vocab_count / len(tokens)
        processed_query = " ".join(tokens)

        # Convert user question to TF-IDF vector and compute cosine similarity
        query_vector = self.vectorizer.transform([processed_query])
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()

        best_phrase_idx = int(similarities.argmax())
        best_score = float(similarities[best_phrase_idx]) * vocab_coverage

        # Reject low-similarity matches so unrelated questions get the fallback reply
        if best_score < self.similarity_threshold:
            return {
                "matched": False,
                "answer": FALLBACK_RESPONSE,
                "matched_question": None,
                "category": None,
                "similarity": round(best_score, 4),
            }

        faq_item = self.faqs[self.question_to_faq_index[best_phrase_idx]]
        return {
            "matched": True,
            "answer": faq_item["answer"],
            "matched_question": faq_item["question"],
            "category": faq_item.get("category"),
            "similarity": round(best_score, 4),
        }
