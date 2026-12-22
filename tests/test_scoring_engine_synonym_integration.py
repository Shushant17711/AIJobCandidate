"""
Unit tests for ScoringEngine integration with SynonymManager.
"""

import pytest
from src.scoring_engine import ScoringEngine
from src.synonym_manager import SynonymManager
from src.models import ResumeDocument, ProcessedResume, JobDescription


class TestScoringEngineSynonymIntegration:
    """Test suite for ScoringEngine synonym matching integration."""

    @pytest.fixture
    def synonym_manager(self):
        """Create a SynonymManager instance with test data."""
        manager = SynonymManager()
        # Add test synonym groups
        manager.add_synonym_group("JavaScript", ["JS", "ECMAScript", "ES6"])
        manager.add_synonym_group("Kubernetes", ["K8s", "K8"])
        manager.add_synonym_group("Python", ["Py"])
        return manager

    @pytest.fixture
    def engine_with_synonyms(self, synonym_manager):
        """Create a ScoringEngine instance with synonym support."""
        return ScoringEngine(synonym_manager=synonym_manager)

    def test_synonym_manager_initialized(self, engine_with_synonyms):
        """Test that SynonymManager is properly initialized in ScoringEngine."""
        assert engine_with_synonyms.synonym_manager is not None
        assert isinstance(engine_with_synonyms.synonym_manager, SynonymManager)

    def test_skill_match_with_exact_synonym(self, engine_with_synonyms):
        """Test that synonym matches are treated as exact matches."""
        resume_skills = ["JS", "Python", "React"]
        required_skills = ["JavaScript", "Python", "React"]

        score, matched, missing, skill_matches, missing_critical = engine_with_synonyms.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # All skills should match (JS is synonym of JavaScript)
        assert score == 100.0
        assert len(matched) == 3
        assert "javascript" in matched
        assert "python" in matched
        assert "react" in matched
        assert len(missing) == 0
        assert len(skill_matches) == 3
        assert len(missing_critical) == 0

    def test_skill_match_with_multiple_synonyms(self, engine_with_synonyms):
        """Test matching with multiple synonym variations."""
        resume_skills = ["K8s", "Py", "Docker"]
        required_skills = ["Kubernetes", "Python", "Docker"]

        score, matched, missing, skill_matches, missing_critical = engine_with_synonyms.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # All skills should match via synonyms
        assert score == 100.0
        assert len(matched) == 3
        assert "kubernetes" in matched
        assert "python" in matched
        assert "docker" in matched
        assert len(missing) == 0
        assert len(skill_matches) == 3
        assert len(missing_critical) == 0

    def test_skill_match_synonym_and_exact_mix(self, engine_with_synonyms):
        """Test matching with a mix of exact matches and synonym matches."""
        resume_skills = ["JavaScript", "K8s", "React"]
        required_skills = ["JS", "Kubernetes", "React"]

        score, matched, missing, skill_matches, missing_critical = engine_with_synonyms.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # All should match (bidirectional synonyms)
        assert score == 100.0
        assert len(matched) == 3
        assert len(missing) == 0
        assert len(skill_matches) == 3
        assert len(missing_critical) == 0

    def test_skill_match_partial_synonym_match(self, engine_with_synonyms):
        """Test partial matching when some skills match via synonyms."""
        resume_skills = ["JS", "Docker"]
        required_skills = ["JavaScript", "Python", "React"]

        score, matched, missing, skill_matches, missing_critical = engine_with_synonyms.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # Only JavaScript should match via JS synonym
        assert abs(score - 33.33) < 0.1
        assert len(matched) == 1
        assert "javascript" in matched
        assert len(missing) == 2
        assert "python" in missing
        assert "react" in missing
        assert len(skill_matches) == 3
        assert len(missing_critical) == 0  # No weights provided

    def test_skill_match_no_synonym_match(self, engine_with_synonyms):
        """Test that non-synonyms don't match."""
        resume_skills = ["Ruby", "Rails"]
        required_skills = ["Python", "Django"]

        score, matched, missing, skill_matches, missing_critical = engine_with_synonyms.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # No matches expected (Ruby is not a synonym of Python)
        assert len(matched) == 0
        assert len(missing) == 2
        assert len(skill_matches) == 2
        assert len(missing_critical) == 0  # No weights provided

    def test_calculate_score_with_synonym_matches(self, engine_with_synonyms):
        """Test full score calculation with synonym matches."""
        doc = ResumeDocument(
            file_path="test.txt",
            candidate_name="Test Candidate",
            raw_text="Software engineer with JS and K8s experience",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["JS", "K8s", "Docker"],
            keywords=["software", "engineer", "js", "k8s", "docker"],
            experience_years=5
        )

        job_desc = JobDescription(
            raw_text="Looking for experienced software engineer with JavaScript and Kubernetes experience in cloud infrastructure",
            required_skills=["JavaScript", "Kubernetes", "Docker"],
            keywords=["software", "engineer",
                      "javascript", "kubernetes", "docker"]
        )

        candidate_score = engine_with_synonyms.calculate_score(
            resume, job_desc)

        # Should have high score due to synonym matches
        assert candidate_score.total_score > 75.0
        assert len(candidate_score.matched_skills) == 3
        assert len(candidate_score.missing_skills) == 0

    def test_default_synonym_manager_initialization(self):
        """Test that ScoringEngine creates default SynonymManager if none provided."""
        engine = ScoringEngine()
        assert engine.synonym_manager is not None
        assert isinstance(engine.synonym_manager, SynonymManager)

    def test_synonym_match_case_insensitive(self, engine_with_synonyms):
        """Test that synonym matching is case-insensitive."""
        resume_skills = ["js", "PYTHON"]
        required_skills = ["JavaScript", "python"]

        score, matched, missing, skill_matches, missing_critical = engine_with_synonyms.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # Both should match (case-insensitive)
        assert score == 100.0
        assert len(matched) == 2
        assert len(missing) == 0
        assert len(skill_matches) == 2
        assert len(missing_critical) == 0
