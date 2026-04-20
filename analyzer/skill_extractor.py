"""
Skill extractor using spaCy en_core_web_sm NER.
Extracts named entities of types commonly associated with skills:
ORG, PRODUCT, GPE, WORK_OF_ART, and any token tagged as a proper noun.
"""

import spacy

_nlp = None


def _get_nlp():
    global _nlp
    if _nlp is None:
        _nlp = spacy.load("en_core_web_sm")
    return _nlp


# Entity labels spaCy uses that tend to capture tech skills
_SKILL_LABELS = {"ORG", "PRODUCT", "GPE", "WORK_OF_ART"}

# Common tech/skill keywords to also capture as plain tokens
_SKILL_KEYWORDS = {
    "python", "django", "flask", "fastapi", "javascript", "typescript",
    "react", "vue", "angular", "node", "nodejs", "sql", "postgresql",
    "mysql", "mongodb", "redis", "docker", "kubernetes", "aws", "azure",
    "gcp", "git", "linux", "bash", "rest", "graphql", "tensorflow",
    "pytorch", "scikit-learn", "pandas", "numpy", "nlp", "machine learning",
    "deep learning", "ci/cd", "jenkins", "terraform", "ansible", "java",
    "c++", "c#", "go", "rust", "swift", "kotlin", "scala", "r",
    "tableau", "power bi", "excel", "spark", "hadoop", "kafka",
}


def extract_skills(text: str) -> list[str]:
    """
    Extract skills from text using spaCy en_core_web_sm.
    Returns a deduplicated sorted list of skill strings.
    """
    if not text:
        return []

    nlp = _get_nlp()
    doc = nlp(text)

    found = set()

    # Named entities likely to be technologies/tools
    for ent in doc.ents:
        if ent.label_ in _SKILL_LABELS:
            found.add(ent.text.strip())

    # Keyword scan for common tech terms not always caught by NER
    text_lower = text.lower()
    for keyword in _SKILL_KEYWORDS:
        if keyword in text_lower:
            found.add(keyword.title() if " " not in keyword else keyword.title())

    return sorted(found)
