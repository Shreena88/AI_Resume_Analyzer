# Feature: ai-resume-analyzer, Property 5: Skill extraction is case-insensitive and deduplicated
import random
import string

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from analyzer.skill_extractor import SKILL_VOCABULARY, extract_skills


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _random_case(skill: str) -> str:
    """Return *skill* with each character randomly upper- or lower-cased."""
    return "".join(
        c.upper() if random.random() > 0.5 else c.lower() for c in skill
    )


# Hypothesis strategy: pick 1-5 skills, randomise their case, repeat each 1-3 times,
# join with spaces/newlines, and optionally surround with noise text.
_skill_list = list(SKILL_VOCABULARY)

_noise_strategy = st.text(
    alphabet=st.characters(whitelist_categories=("Lu", "Ll", "Nd", "Zs")),
    min_size=0,
    max_size=50,
)


@st.composite
def skill_text_strategy(draw):
    """
    Generate a text string that contains a known subset of SKILL_VOCABULARY
    in random case and with random repetitions.

    Returns (text, expected_canonical_skills).
    """
    # Choose 1-5 distinct skills
    num_skills = draw(st.integers(min_value=1, max_value=5))
    chosen = draw(
        st.lists(
            st.sampled_from(_skill_list),
            min_size=num_skills,
            max_size=num_skills,
            unique=True,
        )
    )

    fragments = []
    for skill in chosen:
        # Repeat each skill 1-3 times
        repetitions = draw(st.integers(min_value=1, max_value=3))
        for _ in range(repetitions):
            cased = draw(
                st.one_of(
                    st.just(skill.upper()),
                    st.just(skill.lower()),
                    st.just(skill),  # canonical
                )
            )
            noise_before = draw(_noise_strategy)
            noise_after = draw(_noise_strategy)
            # Wrap skill with spaces so word-boundary matching works
            fragments.append(f"{noise_before} {cased} {noise_after}")

    text = "\n".join(fragments)
    return text, set(chosen)


# ---------------------------------------------------------------------------
# Property 5 – case-insensitive deduplication
# Validates: Requirements 3.1, 3.2, 3.3
# ---------------------------------------------------------------------------

@given(data=skill_text_strategy())
@settings(max_examples=100, deadline=None)
def test_property5_case_insensitive_deduplication(data):
    """
    For any text containing skills from SKILL_VOCABULARY in any case/repetition,
    extract_skills should return each matching skill exactly once (deduplicated)
    in its canonical vocabulary form.

    Validates: Requirements 3.1, 3.2, 3.3
    """
    text, expected_skills = data
    result = extract_skills(text)

    # Result must be a list
    assert isinstance(result, list), "extract_skills must return a list"

    # No duplicates
    assert len(result) == len(set(result)), (
        f"Result contains duplicates: {result}"
    )

    # Every returned skill is in SKILL_VOCABULARY (canonical form)
    for skill in result:
        assert skill in SKILL_VOCABULARY, (
            f"Returned skill {skill!r} is not in SKILL_VOCABULARY"
        )

    # Every expected skill must appear in the result
    for skill in expected_skills:
        assert skill in result, (
            f"Expected skill {skill!r} not found in result {result!r}\n"
            f"Input text: {text!r}"
        )


# ---------------------------------------------------------------------------
# Unit tests
# ---------------------------------------------------------------------------

def test_empty_text_returns_empty_list():
    assert extract_skills("") == []


def test_none_like_empty_string():
    assert extract_skills("   ") == []


def test_known_skill_uppercase():
    result = extract_skills("I know PYTHON and DOCKER")
    assert "Python" in result
    assert "Docker" in result


def test_known_skill_lowercase():
    result = extract_skills("experience with python and django")
    assert "Python" in result
    assert "Django" in result


def test_known_skill_mixed_case():
    result = extract_skills("Proficient in PyThOn and mAcHiNe LeArNiNg")
    assert "Python" in result
    assert "Machine Learning" in result


def test_canonical_form_returned():
    """Regardless of input case, the canonical vocabulary form is returned."""
    result = extract_skills("SCIKIT-LEARN and SPACY and NLP")
    assert "scikit-learn" in result
    assert "spaCy" in result
    assert "NLP" in result


def test_deduplication_same_skill_repeated():
    result = extract_skills("Python python PYTHON")
    assert result.count("Python") == 1


def test_no_vocabulary_skills_returns_empty():
    result = extract_skills("I enjoy hiking and cooking on weekends")
    assert result == []


def test_multi_word_skill_matched():
    result = extract_skills("I have experience with REST API and Machine Learning")
    assert "REST API" in result
    assert "Machine Learning" in result


def test_all_vocabulary_skills_detected():
    text = " ".join(SKILL_VOCABULARY)
    result = extract_skills(text)
    for skill in SKILL_VOCABULARY:
        assert skill in result, f"Expected {skill!r} in result but got {result!r}"


def test_result_contains_no_duplicates_for_repeated_input():
    text = "Python Python Python Django django DJANGO"
    result = extract_skills(text)
    assert result.count("Python") == 1
    assert result.count("Django") == 1
