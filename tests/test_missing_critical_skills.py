"""
Unit tests for missing critical skills detection.
"""

import pytest
from src.scoring_engine import ScoringEngine
from src.models import ResumeDocument, ProcessedResume, JobDescription


class TestMissingCriticalSkills:
    """Test suite for missing critical skills detection."""

    @pytest.fixture
    def engine(self):
        """Create a ScoringEngine instance for testing."""
        return ScoringEngine()

    def test_missing_critical_skills_with_high_weights(self, engine):
        """Test that skills with weight > 0.7 are identified as critical when missing."""
        resume_skills = ["Python", "Django"]
        required_skills = ["Python", "JavaScript", "React", "Docker"]
        skill_weights = {
            "python": 0.8,      # Critical, but matched
            "javascript": 0.9,  # Critical and missing
            "react": 0.5,       # Not critical, missing
            "docker": 0.75      # Critical and missing
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills, skill_weights=skill_weights
        )

        # Verify missing critical skills
        assert len(missing_critical) == 2
        assert "javascript" in missing_critical
        assert "docker" in missing_critical
        assert "react" not in missing_critical  # Weight is 0.5, not critical

    def test_missing_critical_skills_no_critical_missing(self, engine):
        """Test when all critical skills are matched."""
        resume_skills = ["Python", "JavaScript", "React"]
        required_skills = ["Python", "JavaScript", "React", "Docker"]
        skill_weights = {
            "python": 0.8,      # Critical and matched
            "javascript": 0.9,  # Critical and matched
            "react": 0.75,      # Critical and matched
            "docker": 0.5       # Not critical, missing
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills, skill_weights=skill_weights
        )

        # No critical skills should be missing
        assert len(missing_critical) == 0
        assert len(missing) == 1
        assert "docker" in missing

    def test_missing_critical_skills_no_weights_provided(self, engine):
        """Test that no critical skills are identified when weights are not provided."""
        resume_skills = ["Python"]
        required_skills = ["Python", "JavaScript", "React"]

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # Without weights, no skills should be marked as critical
        assert len(missing_critical) == 0
        assert len(missing) == 2

    def test_missing_critical_skills_empty_resume(self, engine):
        """Test critical skills detection when resume has no skills."""
        resume_skills = []
        required_skills = ["Python", "JavaScript", "React"]
        skill_weights = {
            "python": 0.8,
            "javascript": 0.9,
            "react": 0.6
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills, skill_weights=skill_weights
        )

        # All critical skills should be missing
        assert len(missing_critical) == 2
        assert "python" in missing_critical
        assert "javascript" in missing_critical
        assert "react" not in missing_critical  # Weight is 0.6, not critical

    def test_missing_critical_skills_boundary_weight(self, engine):
        """Test that weight exactly at 0.7 is not considered critical."""
        resume_skills = ["Python"]
        required_skills = ["Python", "JavaScript", "React"]
        skill_weights = {
            "python": 0.8,
            "javascript": 0.7,   # Exactly 0.7, should NOT be critical
            "react": 0.71        # Just above 0.7, should be critical
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills, skill_weights=skill_weights
        )

        # Only React should be critical (weight > 0.7)
        assert len(missing_critical) == 1
        assert "react" in missing_critical
        assert "javascript" not in missing_critical

    def test_missing_critical_skills_in_candidate_score(self, engine):
        """Test that missing critical skills are included in CandidateScore."""
        doc = ResumeDocument(
            file_path="test.txt",
            candidate_name="Test Candidate",
            raw_text="Python developer with Django experience",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "Django"],
            keywords=["python", "django"],
            experience_years=3
        )

        job_desc = JobDescription(
            raw_text="Looking for experienced Python, JavaScript, and AWS developer with strong technical skills",
            required_skills=["Python", "JavaScript", "AWS"],
            keywords=["python", "javascript", "aws"],
            skill_weights={
                "python": 0.8,
                "javascript": 0.9,
                "aws": 0.85
            }
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Verify missing critical skills are in the score
        assert candidate_score.missing_critical_skills is not None
        assert len(candidate_score.missing_critical_skills) == 2
        assert "javascript" in candidate_score.missing_critical_skills
        assert "aws" in candidate_score.missing_critical_skills
        assert "python" not in candidate_score.missing_critical_skills

    def test_missing_critical_skills_with_default_weights(self, engine):
        """Test that default weight of 0.5 doesn't mark skills as critical."""
        resume_skills = ["Python"]
        required_skills = ["Python", "JavaScript", "React"]
        skill_weights = {
            "python": 0.8
            # JavaScript and React will get default weight of 0.5
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills, skill_weights=skill_weights
        )

        # Only skills with explicit high weights should be critical
        assert len(missing_critical) == 0
        assert len(missing) == 2
