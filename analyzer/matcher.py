from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def compute_similarity(resume_text: str, job_text: str) -> float:
    """Return cosine similarity as a percentage (0.00–100.00)."""
    if not resume_text or not job_text:
        return 0.0
    vectorizer = TfidfVectorizer()
    tfidf = vectorizer.fit_transform([resume_text, job_text])
    score = cosine_similarity(tfidf[0], tfidf[1])[0][0]
    return round(float(score) * 100, 2)
