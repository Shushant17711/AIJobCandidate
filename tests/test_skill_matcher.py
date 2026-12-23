"""Names that are also ordinary words are reported only when the technology is meant."""

import pytest

from src.skill_matcher import SkillMatcher
from src.skill_normalizer import SkillNormalizer


@pytest.fixture(scope="module")
def find():
    normalizer = SkillNormalizer()
    matcher = SkillMatcher(normalizer.variation_to_canonical)
    return lambda text: {normalizer.normalize(m.text) for m in matcher.find(text)}


@pytest.mark.parametrize("text", [
    "I go to the office daily and express my ideas.",
    "I excel at spring cleaning and like the rest of the team.",
    "Please send us your CV by Monday.",
    "Started in Spring 2021.",
    "Vitamin C and Plan B",
    "Head of R&D",
    "We offer flexible hours, less travel and a swift reply.",
])
def test_ordinary_words_are_not_skills(find, text):
    assert find(text) == set()


@pytest.mark.parametrize("text, skills", [
    ("Python, Go, Rust", {"Python", "Go", "Rust"}),
    ("python, go, rust", {"Python", "Go", "Rust"}),
    ("Experience in Go, R and C.", {"Go", "R", "C"}),
    ("Go developer", {"Go"}),
    ("Built services with Spring on PostgreSQL", {"Spring", "PostgreSQL"}),
    ("JavaScript, C++, C#, Node.js", {"JavaScript", "C++", "C#", "Node.js"}),
    ("Advanced Excel skills", {"Excel"}),
])
def test_technology_is_found(find, text, skills):
    assert find(text) == skills
