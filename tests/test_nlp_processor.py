"""
Unit tests for the NLP Processor module.
"""

import pytest
from src.nlp_processor import NLPProcessor


class TestNLPProcessor:
    """Test suite for NLPProcessor class."""

    @pytest.fixture
    def processor(self):
        """Create an NLPProcessor instance for testing."""
        return NLPProcessor()

    def test_extract_entities_with_sample_text(self, processor):
        """Test entity extraction with sample resume text."""
        text = """
        John Smith worked at Google in Mountain View from 2018 to 2022.
        He also worked at Microsoft in Seattle from 2015 to 2018.
        """

        entities = processor.extract_entities(text)

        # Check that we extracted entities
        assert 'PERSON' in entities
        assert 'ORG' in entities
        assert 'GPE' in entities
        assert 'DATE' in entities

        # Verify specific entities
        assert 'John Smith' in entities['PERSON']
        assert 'Google' in entities['ORG'] or 'Microsoft' in entities['ORG']
        assert 'Mountain View' in entities['GPE'] or 'Seattle' in entities['GPE']

    def test_extract_entities_empty_text(self, processor):
        """Test entity extraction with empty text."""
        entities = processor.extract_entities("")
        assert entities == {}

    def test_extract_skills_with_known_skills(self, processor):
        """Test skill extraction with known technical skills."""
        text = """
        Proficient in Python, JavaScript, and Java.
        Experience with React, Django, and PostgreSQL.
        Familiar with Docker and Kubernetes.
        """

        skills = processor.extract_skills(text)

        # Check that skills were found
        assert len(skills) > 0

        # Check for specific skills (case-insensitive)
        skills_lower = [s.lower() for s in skills]
        assert 'python' in skills_lower
        assert 'javascript' in skills_lower or 'js' in skills_lower
        assert 'java' in skills_lower

    def test_extract_skills_empty_text(self, processor):
        """Test skill extraction with empty text."""
        skills = processor.extract_skills("")
        assert skills == []

    def test_normalize_skills(self, processor):
        """Test skill normalization with variations."""
        skills = ['python', 'js', 'reactjs', 'postgres', 'k8s']

        normalized = processor.normalize_skills(skills)

        # Check that normalization occurred
        assert 'Python' in normalized
        assert 'JavaScript' in normalized
        assert 'React' in normalized
        assert 'PostgreSQL' in normalized
        assert 'Kubernetes' in normalized

    def test_normalize_skills_removes_duplicates(self, processor):
        """Test that normalization removes duplicate skills."""
        skills = ['python', 'Python', 'py', 'javascript', 'js']

        normalized = processor.normalize_skills(skills)

        # Check that duplicates are removed
        assert normalized.count('Python') == 1
        assert normalized.count('JavaScript') == 1

    def test_extract_keywords(self, processor):
        """Test keyword extraction from sample text."""
        text = """
        Senior Software Engineer with 5 years of experience in web development.
        Strong background in Python and JavaScript frameworks.
        Led multiple projects using Agile methodology.
        """

        keywords = processor.extract_keywords(text, top_n=10)

        # Check that keywords were extracted
        assert len(keywords) > 0
        assert len(keywords) <= 10

    def test_extract_keywords_empty_text(self, processor):
        """Test keyword extraction with empty text."""
        keywords = processor.extract_keywords("")
        assert keywords == []

    def test_extract_experience_years_basic(self, processor):
        """Test experience extraction with basic patterns."""
        text = "Software Engineer with 5 years of experience in Python development."

        years = processor.extract_experience_years(text)

        assert years == 5

    def test_extract_experience_years_multiple_patterns(self, processor):
        """Test experience extraction with various patterns."""
        test_cases = [
            ("10 years of experience", 10),
            ("Experience of 7 years", 7),
            ("3+ years experience", 3),
            ("Over 8 years in software development", 8),
            ("More than 6 years of experience", 6),
        ]

        for text, expected_years in test_cases:
            years = processor.extract_experience_years(text)
            assert years == expected_years, f"Failed for text: {text}"

    def test_extract_experience_years_no_experience(self, processor):
        """Test experience extraction when no experience is mentioned."""
        text = "Recent graduate with a degree in Computer Science."

        years = processor.extract_experience_years(text)

        assert years is None

    def test_extract_experience_years_empty_text(self, processor):
        """Test experience extraction with empty text."""
        years = processor.extract_experience_years("")
        assert years is None
