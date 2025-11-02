"""
Integration test for detailed skill match breakdown.

Demonstrates end-to-end functionality of skill match breakdown
from job description and resume processing to final scoring.
"""

import pytest
from src.scoring_engine import ScoringEngine
from src.models import ResumeDocument, ProcessedResume, JobDescription, SkillMatch


class TestSkillMatchBreakdownIntegration:
    """Integration tests for skill match breakdown."""

    @pytest.fixture
    def engine(self):
        """Create a ScoringEngine instance for testing."""
        return ScoringEngine()

    def test_complete_skill_match_breakdown_workflow(self, engine):
        """Test complete workflow with detailed skill match breakdown."""
        # Create a realistic resume
        doc = ResumeDocument(
            file_path="senior_dev.txt",
            candidate_name="Alice Johnson",
            raw_text="Senior software engineer with 8 years of Python experience. Expert in Django and Flask. Proficient in JavaScript and React. Familiar with Docker.",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "Django", "Flask",
                    "JavaScript", "React", "Docker"],
            keywords=["senior", "software engineer", "python",
                      "django", "flask", "javascript", "react", "docker"],
            experience_years=8,
            skill_proficiencies={
                "python": "expert",
                "django": "expert",
                "flask": "expert",
                "javascript": "intermediate",
                "react": "intermediate",
                "docker": "beginner"
            }
        )

        # Create a job description with importance weights
        job_desc = JobDescription(
            raw_text="We are seeking a senior software engineer with strong Python skills. Django experience is required. JavaScript and React are preferred. AWS and Kubernetes are nice to have.",
            required_skills=["Python", "Django",
                             "JavaScript", "React", "AWS", "Kubernetes"],
            keywords=["senior", "software engineer", "python",
                      "django", "javascript", "react", "aws", "kubernetes"],
            skill_weights={
                "python": 0.9,      # Critical
                "django": 0.85,     # Critical
                "javascript": 0.6,  # Preferred
                "react": 0.6,       # Preferred
                "aws": 0.4,         # Nice to have
                "kubernetes": 0.4   # Nice to have
            }
        )

        # Calculate score
        candidate_score = engine.calculate_score(resume, job_desc)

        # Verify skill_matches is populated
        assert candidate_score.skill_matches is not None
        assert len(candidate_score.skill_matches) == 6

        # Verify matched skills have correct data
        python_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "python")
        assert python_match.resume_skill == "python"
        assert python_match.is_synonym_match is False
        assert python_match.base_score == 1.0
        assert python_match.importance_weight == 0.9
        assert python_match.proficiency_level == "expert"
        assert python_match.proficiency_bonus == 0.2
        # 1.0 * 0.9 * (1 + 0.2) = 1.08
        assert abs(python_match.final_score - 1.08) < 0.01

        django_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "django")
        assert django_match.resume_skill == "django"
        assert django_match.proficiency_level == "expert"
        assert django_match.final_score > 1.0  # Should have bonus

        # Verify missing skills have correct data
        aws_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "aws")
        assert aws_match.resume_skill == ""
        assert aws_match.base_score == 0.0
        assert aws_match.importance_weight == 0.4
        assert aws_match.final_score == 0.0

        k8s_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "kubernetes")
        assert k8s_match.resume_skill == ""
        assert k8s_match.base_score == 0.0
        assert k8s_match.final_score == 0.0

        # Verify missing critical skills
        assert candidate_score.missing_critical_skills is not None
        # AWS and Kubernetes are not critical (weight <= 0.7), so should be empty
        assert len(candidate_score.missing_critical_skills) == 0

        # Verify overall score is good (has most critical skills)
        assert candidate_score.total_score > 70.0

    def test_skill_match_breakdown_with_synonyms(self, engine):
        """Test skill match breakdown includes synonym information."""
        doc = ResumeDocument(
            file_path="dev.txt",
            candidate_name="Bob Smith",
            raw_text="Full stack developer with JS and K8s experience",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["JS", "K8s"],
            keywords=["full stack", "developer", "js", "k8s"],
            skill_proficiencies={
                "js": "intermediate",
                "k8s": "intermediate"
            }
        )

        job_desc = JobDescription(
            raw_text="Looking for a full stack developer with JavaScript and Kubernetes experience for our growing team",
            required_skills=["JavaScript", "Kubernetes"],
            keywords=["full stack", "developer", "javascript", "kubernetes"],
            skill_weights={
                "javascript": 0.8,
                "kubernetes": 0.7
            }
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Verify synonym matches are flagged
        js_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "javascript")
        assert js_match.resume_skill == "js"
        assert js_match.is_synonym_match is True
        assert js_match.base_score == 1.0  # Synonym matches treated as exact

        k8s_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "kubernetes")
        assert k8s_match.resume_skill == "k8s"
        assert k8s_match.is_synonym_match is True
        assert k8s_match.base_score == 1.0

    def test_skill_match_breakdown_identifies_critical_gaps(self, engine):
        """Test that skill match breakdown identifies missing critical skills."""
        doc = ResumeDocument(
            file_path="junior_dev.txt",
            candidate_name="Charlie Brown",
            raw_text="Junior developer with basic Python knowledge and some HTML CSS experience",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "HTML", "CSS"],
            keywords=["junior", "developer", "python", "html", "css"],
            skill_proficiencies={
                "python": "beginner",
                "html": "beginner",
                "css": "beginner"
            }
        )

        job_desc = JobDescription(
            raw_text="We need a senior developer with strong Python Django React and AWS skills for critical infrastructure work",
            required_skills=["Python", "Django", "React", "AWS"],
            keywords=["senior", "developer",
                      "python", "django", "react", "aws"],
            skill_weights={
                "python": 0.9,   # Critical
                "django": 0.85,  # Critical
                "react": 0.8,    # Critical
                "aws": 0.75      # Critical
            }
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Verify missing critical skills are identified
        assert candidate_score.missing_critical_skills is not None
        assert len(candidate_score.missing_critical_skills) == 3
        assert "django" in candidate_score.missing_critical_skills
        assert "react" in candidate_score.missing_critical_skills
        assert "aws" in candidate_score.missing_critical_skills

        # Verify skill_matches shows the gaps
        django_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "django")
        assert django_match.resume_skill == ""
        assert django_match.importance_weight > 0.7

        # Python should be matched but with beginner proficiency
        python_match = next(
            sm for sm in candidate_score.skill_matches if sm.job_skill == "python")
        assert python_match.resume_skill == "python"
        assert python_match.proficiency_level == "beginner"
        assert python_match.proficiency_bonus == 0.0  # No bonus for beginner

        # Overall score should be lower due to missing critical skills
        assert candidate_score.total_score < 50.0
