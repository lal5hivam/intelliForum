import math
import re
from collections import Counter

from .embedding_service import semantic_similarity


TOPIC_KEYWORDS = {
    "Machine Learning": [
        "machine learning",
        "ml",
        "ai",
        "model",
        "dataset",
        "training",
        "embedding",
        "recommendation",
        "personalization",
        "classification",
        "neural",
        "data science",
    ],
    "Web Development": [
        "flask",
        "react",
        "html",
        "css",
        "api",
        "frontend",
        "backend",
        "javascript",
        "tailwind",
        "web",
        "route",
        "server",
    ],
    "Cybersecurity": [
        "security",
        "jwt",
        "token",
        "authentication",
        "privacy",
        "encryption",
        "xss",
        "csrf",
        "cookie",
        "https",
        "password",
        "secure",
    ],
    "Finance": [
        "finance",
        "investment",
        "stock",
        "market",
        "capital market",
        "mutual fund",
        "sip",
        "portfolio",
        "primary market",
        "secondary market",
    ],
    "Career": [
        "career",
        "job",
        "internship",
        "resume",
        "placement",
        "interview",
        "skills",
        "salary",
    ],
    "Education": [
        "study",
        "exam",
        "course",
        "college",
        "learn",
        "education",
        "student",
        "assignment",
    ],
    "Health": [
        "health",
        "doctor",
        "medicine",
        "fitness",
        "mental",
        "diet",
        "medical",
    ],
    "Programming": [
        "python",
        "java",
        "code",
        "programming",
        "algorithm",
        "function",
        "bug",
        "debug",
    ],
    "Database": [
        "mongodb",
        "sql",
        "database",
        "schema",
        "index",
        "collection",
        "query",
        "postgres",
    ],
    "Cloud Computing": [
        "cloud",
        "aws",
        "azure",
        "gcp",
        "deployment",
        "docker",
        "kubernetes",
        "scaling",
    ],
}

TAG_KEYWORDS = {
    "flask": "Flask",
    "jwt": "JWT",
    "authentication": "Authentication",
    "auth": "Authentication",
    "backend": "Backend",
    "security": "Security",
    "secure": "Security",
    "recommendation": "Recommendation System",
    "personalization": "Personalization",
    "interest": "User Interest",
    "embedding": "Embeddings",
    "machine learning": "Machine Learning",
    "ml": "Machine Learning",
    "python": "Python",
    "data science": "Data Science",
    "mongodb": "MongoDB",
    "sql": "SQL",
    "database": "Database Design",
    "localstorage": "localStorage",
    "cookie": "Cookies",
    "cookies": "Cookies",
    "xss": "XSS",
    "capital market": "Capital Market",
    "stock market": "Stock Market",
    "primary market": "Primary Market",
    "secondary market": "Secondary Market",
    "finance": "Finance Basics",
    "cloud": "Cloud",
    "docker": "Docker",
}

BEGINNER_HINTS = ["what is", "how to start", "basic", "explain", "simple", "beginner", "new to"]
INTERMEDIATE_HINTS = ["implement", "integrate", "optimize", "best way", "store tokens", "protect routes"]
ADVANCED_HINTS = [
    "architecture",
    "scaling",
    "distributed",
    "embedding",
    "recommendation",
    "performance",
    "hybrid",
    "ranking",
]

ABUSIVE_WORDS = {
    "stupid",
    "idiot",
    "dumb",
    "hate",
    "trash",
    "kill",
    "moron",
    "shut up",
}
LOW_EFFORT = {"ok", "nice", "lol", "idk", "thanks", "cool", "hmm"}


def normalize_text(text):
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def tokenize(text):
    return re.findall(r"[a-zA-Z][a-zA-Z0-9+#.-]{1,}", normalize_text(text))


def classify_topic(text):
    clean = normalize_text(text)
    scores = {}
    for topic, keywords in TOPIC_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword in clean:
                score += 2 if " " in keyword else 1
        scores[topic] = score
    best_topic, best_score = max(scores.items(), key=lambda item: item[1])
    return best_topic if best_score > 0 else "General Discussion"


def classify_sub_topic(name, description, tags=None, category=None):
    parts = [name or "", description or "", category or "", " ".join(tags or [])]
    return classify_topic(" ".join(parts))


def auto_tag_question(title, body, manual_tags=None):
    clean = normalize_text(f"{title} {body}")
    tags = []
    for tag in manual_tags or []:
        if tag and tag not in tags:
            tags.append(tag)
    for keyword, tag in TAG_KEYWORDS.items():
        if keyword in clean and tag not in tags:
            tags.append(tag)

    if len(tags) < 3:
        words = [
            word
            for word, count in Counter(tokenize(clean)).most_common(20)
            if len(word) > 3 and count >= 1
        ]
        for word in words:
            candidate = word.replace("-", " ").title()
            if candidate not in tags:
                tags.append(candidate)
            if len(tags) >= 6:
                break
    return tags[:6]


def detect_difficulty(text):
    clean = normalize_text(text)
    if any(hint in clean for hint in ADVANCED_HINTS):
        return "Advanced"
    if any(hint in clean for hint in INTERMEDIATE_HINTS):
        return "Intermediate"
    if any(hint in clean for hint in BEGINNER_HINTS):
        return "Beginner"
    if len(tokenize(clean)) > 90:
        return "Intermediate"
    return "Beginner"


def summarize_text(text, max_sentences=2):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if not text:
        return ""
    sentences = re.split(r"(?<=[.!?])\s+", text)
    meaningful = [sentence.strip() for sentence in sentences if len(sentence.split()) >= 6]
    if not meaningful:
        return text[:220]
    return " ".join(meaningful[:max_sentences])[:500]


def toxicity_score(text):
    clean = normalize_text(text)
    words = tokenize(clean)
    if not clean:
        return 0.0
    score = 0.0
    for bad_word in ABUSIVE_WORDS:
        if bad_word in clean:
            score += 0.35
    if clean in LOW_EFFORT or len(words) <= 2:
        score += 0.25
    if len(re.findall(r"https?://", clean)) > 2:
        score += 0.35
    if re.search(r"(.{4,})\1{2,}", clean):
        score += 0.3
    uppercase_ratio = sum(1 for char in text if char.isupper()) / max(len(text), 1)
    if uppercase_ratio > 0.55 and len(text) > 20:
        score += 0.2
    return min(round(score, 3), 1.0)


def is_spam_or_low_effort(text):
    clean = normalize_text(text)
    return clean in LOW_EFFORT or len(tokenize(clean)) <= 2 or toxicity_score(clean) >= 0.45


def answer_quality_score(question_text, answer_text):
    answer_words = tokenize(answer_text)
    if not answer_words:
        return 0

    question_words = set(tokenize(question_text))
    overlap = len(question_words.intersection(answer_words)) / max(len(question_words), 1)
    relevance = max(overlap, semantic_similarity(question_text, answer_text))
    length_score = min(math.log(len(answer_words) + 1, 80), 1.0)
    clarity_score = 1.0 if len(re.findall(r"[.!?]", answer_text)) else 0.65
    toxicity_penalty = toxicity_score(answer_text)
    formatting_score = 0.1 if any(marker in answer_text for marker in ["-", "1.", "`", "\n"]) else 0.0

    raw = (
        0.38 * relevance
        + 0.26 * length_score
        + 0.22 * clarity_score
        + 0.14 * (1 - toxicity_penalty)
        + formatting_score
    )
    return int(max(0, min(100, round(raw * 100))))
