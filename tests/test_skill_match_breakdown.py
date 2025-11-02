"""
Unit tests for detailed skill match breakdown functionality.

Tests that SkillMatch objects are properly created with all required fields
populated correctly for both matched and missing skills.
"""

import pytest
from src.scoring_engine import ScoringEngine
from src.models import SkillMatch


class TestSkillMatchBreakdown:
    """Test suite for detailed skill match breakdown."""

    @pytest.fixture
    def engine(self):
        """Create a ScoringEngine instance for testing."""
        return ScoringEngine()

    def test_skill_match_all_fields_populated_for_exact_match(self, engine):
        """Test that all SkillMatch fields are populated correctly for exact matches."""
        resume_skills = ["Python", "JavaScript", "React"]
        required_skills = ["Python", "JavaScript", "React"]
        skill_weights = {
            "python": 0.8,
            "javascript": 0.7,
            "react": 0.6
        }
        skill_proficiencies = {
            "python": "expert",
            "javascript": "intermediate",
            "react": "beginner"
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills,
            skill_weights=skill_weights,
            skill_proficiencies=skill_proficiencies
        )

        # Verify we have skill matches for all required skills
        assert len(skill_matches) == 3

        # Check Python match (expert proficiency)
        python_match = next(
            sm for sm in skill_matches if sm.job_skill == "python")
        assert python_match.job_skill == "python"
        assert python_match.resume_skill == "python"
        assert python_match.is_synonym_match is False
        assert python_match.base_score == 1.0
        assert python_match.importance_weight == 0.8
        assert python_match.proficiency_level == "expert"
        assert python_match.proficiency_bonus == 0.2
        # 1.0 * 0.8 * (1 + 0.2) = 0.96
        assert abs(python_match.final_score - 0.96) < 0.01

        # Check JavaScript match (intermediate proficiency)
        js_match = next(
            sm for sm in skill_matches if sm.job_skill == "javascript")
        assert js_match.job_skill == "javascript"
        assert js_match.resume_skill == "javascript"
        assert js_match.is_synonym_match is False
        assert js_match.base_score == 1.0
        assert js_match.importance_weight == 0.7
        assert js_match.proficiency_level == "intermediate"
        assert js_match.proficiency_bonus == 0.0
        assert abs(js_match.final_score - 0.7) < 0.01  # 1.0 * 0.7 * 1.0

        # Check React match (beginner proficiency)
        react_match = next(
            sm for sm in skill_matches if sm.job_skill == "react")
        assert react_match.job_skill == "react"
        assert react_match.resume_skill == "react"
        assert react_match.is_synonym_match is False
        assert react_match.base_score == 1.0
        assert react_match.importance_weight == 0.6
        assert react_match.proficiency_level == "beginner"
        assert react_match.proficiency_bonus == 0.0
        assert abs(react_match.final_score - 0.6) < 0.01  # 1.0 * 0.6 * 1.0

    def test_skill_match_missing_skills_included(self, engine):
        """Test that missing skills are included in skill_matches with appropriate values."""
        resume_skills = ["Python"]
        required_skills = ["Python", "JavaScript", "React"]
        skill_weights = {
            "python": 0.8,
            "javascript": 0.9,  # Critical skill
            "react": 0.6
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills,
            skill_weights=skill_weights
        )

        # Verify we have skill matches for all required skills (matched + missing)
        assert len(skill_matches) == 3
        assert len(matched) == 1
        assert len(missing) == 2

        # Check matched skill (Python)
        python_match = next(
            sm for sm in skill_matches if sm.job_skill == "python")
        assert python_match.resume_skill == "python"
        assert python_match.base_score == 1.0
        assert python_match.final_score > 0

        # Check missing skills (JavaScript and React)
        js_match = next(
            sm for sm in skill_matches if sm.job_skill == "javascript")
        assert js_match.job_skill == "javascript"
        assert js_match.resume_skill == ""  # Empty for missing skills
        assert js_match.is_synonym_match is False
        assert js_match.base_score == 0.0
        assert js_match.importance_weight == 0.9
        assert js_match.proficiency_level == "intermediate"  # Default
        assert js_match.final_score == 0.0

        react_match = next(
            sm for sm in skill_matches if sm.job_skill == "react")
        assert react_match.job_skill == "react"
        assert react_match.resume_skill == ""
        assert react_match.base_score == 0.0
        assert react_match.final_score == 0.0

    def test_skill_match_synonym_match_flagged(self, engine):
        """Test that synonym matches are properly flagged in SkillMatch objects."""
        resume_skills = ["JS", "Python"]
        required_skills = ["JavaScript", "Python"]

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # Find the JavaScript match
        js_match = next(
            sm for sm in skill_matches if sm.job_skill == "javascript")
        assert js_match.job_skill == "javascript"
        assert js_match.resume_skill == "js"
        assert js_match.is_synonym_match is True
        assert js_match.base_score == 1.0

        # Python should be exact match
        python_match = next(
            sm for sm in skill_matches if sm.job_skill == "python")
        assert python_match.is_synonym_match is False

    def test_skill_match_default_weights_applied(self, engine):
        """Test that default weights (0.5) are applied when not specified."""
        resume_skills = ["Python", "JavaScript"]
        required_skills = ["Python", "JavaScript", "React"]
        # No skill_weights provided

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # All skills should have default weight of 0.5
        for skill_match in skill_matches:
            assert skill_match.importance_weight == 0.5

    def test_skill_match_default_proficiency_applied(self, engine):
        """Test that default proficiency (intermediate) is applied when not specified."""
        resume_skills = ["Python", "JavaScript"]
        required_skills = ["Python", "JavaScript"]
        # No skill_proficiencies provided

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills
        )

        # All skills should have default proficiency of intermediate
        for skill_match in skill_matches:
            assert skill_match.proficiency_level == "intermediate"
            assert skill_match.proficiency_bonus == 0.0

    def test_skill_match_weighted_scoring_calculation(self, engine):
        """Test that final_score is calculated correctly with weights and bonuses."""
        resume_skills = ["Python"]
        required_skills = ["Python"]
        skill_weights = {"python": 0.8}
        skill_proficiencies = {"python": "expert"}

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills,
            skill_weights=skill_weights,
            skill_proficiencies=skill_proficiencies
        )

        python_match = skill_matches[0]
        # final_score = base_score * importance_weight * (1 + proficiency_bonus)
        # = 1.0 * 0.8 * (1 + 0.2) = 0.96
        expected_final_score = 1.0 * 0.8 * (1 + 0.2)
        assert abs(python_match.final_score - expected_final_score) < 0.01

    def test_skill_match_partial_match_score(self, engine):
        """Test that partial matches (fuzzy matching) have appropriate base_score."""
        resume_skills = ["react-native"]
        required_skills = ["React"]

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills
        )

        react_match = skill_matches[0]
        assert react_match.job_skill == "react"
        assert react_match.resume_skill == "react-native"
        # Fuzzy match should have base_score < 1.0 (substring match gets 0.8)
        assert 0.0 < react_match.base_score <= 0.8
        assert react_match.is_synonym_match is False

    def test_skill_match_empty_resume_all_missing(self, engine):
        """Test that all skills are marked as missing when resume has no skills."""
        resume_skills = []
        required_skills = ["Python", "JavaScript", "React"]
        skill_weights = {
            "python": 0.8,
            "javascript": 0.9,
            "react": 0.6
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills,
            skill_weights=skill_weights
        )

        # No skill_matches when resume is empty
        assert len(skill_matches) == 0
        assert len(matched) == 0
        assert len(missing) == 3
        assert len(missing_critical) == 2  # Python and JavaScript

    def test_skill_match_breakdown_in_candidate_score(self, engine):
        """Test that skill_matches are properly stored in CandidateScore."""
        from src.models import ResumeDocument, ProcessedResume, JobDescription

        doc = ResumeDocument(
            file_path="test.txt",
            candidate_name="Test Candidate",
            raw_text="Python and JavaScript developer",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "JavaScript"],
            keywords=["python", "javascript"],
            skill_proficiencies={"python": "expert",
                                 "javascript": "intermediate"}
        )

        job_desc = JobDescription(
            raw_text="Looking for an experienced Python JavaScript React developer with strong technical skills",
            required_skills=["Python", "JavaScript", "React"],
            keywords=["python", "javascript", "react"],
            skill_weights={"python": 0.8, "javascript": 0.7, "react": 0.6}
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Verify skill_matches is populated
        assert candidate_score.skill_matches is not None
        assert len(candidate_score.skill_matches) == 3

        # Verify all SkillMatch objects are valid
        for skill_match in candidate_score.skill_matches:
            assert isinstance(skill_match, SkillMatch)
            assert skill_match.job_skill in ["python", "javascript", "react"]
            assert 0.0 <= skill_match.base_score <= 1.0
            assert 0.0 <= skill_match.importance_weight <= 1.0
            assert skill_match.proficiency_level in [
                "beginner", "intermediate", "expert"]
            assert 0.0 <= skill_match.proficiency_bonus <= 1.0
            assert 0.0 <= skill_match.final_score <= 2.0

    def test_skill_match_missing_critical_skills_identified(self, engine):
        """Test that missing critical skills (weight > 0.7) are properly identified."""
        resume_skills = ["Python"]
        required_skills = ["Python", "JavaScript", "React", "Docker"]
        skill_weights = {
            "python": 0.8,
            "javascript": 0.9,  # Critical
            "react": 0.75,      # Critical
            "docker": 0.5       # Not critical
        }

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills,
            skill_weights=skill_weights
        )

        # JavaScript and React should be identified as missing critical skills
        assert len(missing_critical) == 2
        assert "javascript" in missing_critical
        assert "react" in missing_critical
        assert "docker" not in missing_critical

        # Verify skill_matches includes all skills
        assert len(skill_matches) == 4
