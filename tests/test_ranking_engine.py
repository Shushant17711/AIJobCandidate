"""
Unit tests for the RankingEngine module.

Tests ranking order, explanation generation, and confidence level assignment.
"""

import pytest
from src.ranking_engine import RankingEngine
from src.models import (
    ResumeDocument, ProcessedResume, CandidateScore,
    RankedCandidate, JobDescription
)


@pytest.fixture
def ranking_engine():
    """Create a RankingEngine instance for testing."""
    return RankingEngine()


@pytest.fixture
def sample_resumes():
    """Create sample processed resumes for testing."""
    resume1 = ProcessedResume(
        document=ResumeDocument(
            file_path="resume1.txt",
            candidate_name="Alice Johnson",
            raw_text="Python developer with 5 years experience",
            file_format="txt"
        ),
        entities={'PERSON': ['Alice Johnson']},
        skills=['python', 'django', 'postgresql'],
        keywords=['python', 'developer', 'experience'],
        experience_years=5
    )

    resume2 = ProcessedResume(
        document=ResumeDocument(
            file_path="resume2.txt",
            candidate_name="Bob Smith",
            raw_text="Java developer with 3 years experience",
            file_format="txt"
        ),
        entities={'PERSON': ['Bob Smith']},
        skills=['java', 'spring', 'mysql'],
        keywords=['java', 'developer', 'experience'],
        experience_years=3
    )

    resume3 = ProcessedResume(
        document=ResumeDocument(
            file_path="resume3.txt",
            candidate_name="Carol White",
            raw_text="Senior Python developer with 8 years experience",
            file_format="txt"
        ),
        entities={'PERSON': ['Carol White']},
        skills=['python', 'django', 'react', 'postgresql'],
        keywords=['python', 'senior', 'developer', 'experience'],
        experience_years=8
    )

    return [resume1, resume2, resume3]


@pytest.fixture
def sample_scores():
    """Create sample candidate scores for testing."""
    score1 = CandidateScore(
        total_score=72.5,
        keyword_match_score=70.0,
        skill_match_score=75.0,
        tfidf_similarity_score=72.0,
        matched_keywords=['python', 'developer'],
        matched_skills=['python', 'django'],
        missing_skills=['react']
    )

    score2 = CandidateScore(
        total_score=45.0,
        keyword_match_score=40.0,
        skill_match_score=50.0,
        tfidf_similarity_score=45.0,
        matched_keywords=['developer'],
        matched_skills=['java'],
        missing_skills=['python', 'django', 'react']
    )

    score3 = CandidateScore(
        total_score=88.0,
        keyword_match_score=85.0,
        skill_match_score=90.0,
        tfidf_similarity_score=88.0,
        matched_keywords=['python', 'senior', 'developer'],
        matched_skills=['python', 'django', 'react'],
        missing_skills=[]
    )

    return [score1, score2, score3]


@pytest.fixture
def sample_job_description():
    """Create a sample job description for testing."""
    return JobDescription(
        raw_text="Looking for a Python developer with Django and React experience",
        required_skills=['python', 'django', 'react'],
        keywords=['python', 'developer', 'django', 'react', 'experience'],
        entities={}
    )


class TestRankingEngine:
    """Test suite for RankingEngine class."""

    def test_rank_candidates_order(self, ranking_engine, sample_resumes, sample_scores):
        """Test that candidates are ranked in descending order by score."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)

        # Should have 3 ranked candidates
        assert len(ranked) == 3

        # Check ranking order (highest score first)
        assert ranked[0].rank == 1
        assert ranked[0].resume.document.candidate_name == "Carol White"
        assert ranked[0].score.total_score == 88.0

        assert ranked[1].rank == 2
        assert ranked[1].resume.document.candidate_name == "Alice Johnson"
        assert ranked[1].score.total_score == 72.5

        assert ranked[2].rank == 3
        assert ranked[2].resume.document.candidate_name == "Bob Smith"
        assert ranked[2].score.total_score == 45.0

    def test_rank_candidates_empty_list(self, ranking_engine):
        """Test ranking with empty lists."""
        ranked = ranking_engine.rank_candidates([], [])
        assert ranked == []

    def test_rank_candidates_mismatched_lengths(self, ranking_engine, sample_resumes, sample_scores):
        """Test that mismatched resume and score lists raise ValueError."""
        with pytest.raises(ValueError, match="must match"):
            ranking_engine.rank_candidates(sample_resumes[:2], sample_scores)

    def test_confidence_level_high(self, ranking_engine, sample_resumes, sample_scores):
        """Test that high scores (>75) get 'high' confidence."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)

        # Carol White has score 88.0
        high_confidence_candidate = ranked[0]
        assert high_confidence_candidate.confidence == 'high'
        assert high_confidence_candidate.score.total_score > 75

    def test_confidence_level_medium(self, ranking_engine, sample_resumes, sample_scores):
        """Test that medium scores (50-75) get 'medium' confidence."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)

        # Alice Johnson has score 72.5
        medium_confidence_candidate = ranked[1]
        assert medium_confidence_candidate.confidence == 'medium'
        assert 50 <= medium_confidence_candidate.score.total_score <= 75

    def test_confidence_level_low(self, ranking_engine, sample_resumes, sample_scores):
        """Test that low scores (<50) get 'low' confidence."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)

        # Bob Smith has score 45.0
        low_confidence_candidate = ranked[2]
        assert low_confidence_candidate.confidence == 'low'
        assert low_confidence_candidate.score.total_score < 50

    def test_generate_explanation_content(self, ranking_engine, sample_resumes, sample_scores, sample_job_description):
        """Test that explanation contains all required information."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)
        candidate = ranked[0]

        explanation = ranking_engine.generate_explanation(
            candidate, sample_job_description)

        # Check that explanation contains key elements
        assert "Carol White" in explanation
        assert "Rank #1" in explanation
        assert "88.0/100" in explanation
        assert "HIGH" in explanation
        assert "Score Breakdown:" in explanation
        assert "Keyword Match:" in explanation
        assert "Skill Match:" in explanation
        assert "Content Similarity:" in explanation
        assert "Matched Keywords" in explanation
        assert "Matched Skills" in explanation
        assert "Missing Skills" in explanation

    def test_generate_explanation_with_missing_skills(self, ranking_engine, sample_resumes, sample_scores, sample_job_description):
        """Test explanation generation for candidate with missing skills."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)
        candidate = ranked[1]  # Alice Johnson with missing 'react' skill

        explanation = ranking_engine.generate_explanation(
            candidate, sample_job_description)

        assert "Missing Skills" in explanation
        assert "react" in explanation.lower()

    def test_generate_explanation_no_missing_skills(self, ranking_engine, sample_resumes, sample_scores, sample_job_description):
        """Test explanation generation for candidate with all required skills."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)
        candidate = ranked[0]  # Carol White with all skills

        explanation = ranking_engine.generate_explanation(
            candidate, sample_job_description)

        assert "All required skills present" in explanation

    def test_compare_candidates(self, ranking_engine, sample_resumes, sample_scores):
        """Test candidate comparison functionality."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)

        comparison = ranking_engine.compare_candidates(ranked[0], ranked[1])

        # Check that comparison contains both candidate names
        assert "Carol White" in comparison
        assert "Alice Johnson" in comparison

        # Check for comparison sections
        assert "Overall Scores:" in comparison
        assert "Score Components:" in comparison
        assert "Skills Comparison:" in comparison
        assert "Missing Skills:" in comparison
        assert "Confidence Levels:" in comparison

        # Check for score difference
        assert "Difference:" in comparison

    def test_compare_candidates_skills_differences(self, ranking_engine, sample_resumes, sample_scores):
        """Test that skill differences are highlighted in comparison."""
        ranked = ranking_engine.rank_candidates(sample_resumes, sample_scores)

        comparison = ranking_engine.compare_candidates(ranked[0], ranked[1])

        # Carol has react, Alice doesn't
        assert "react" in comparison.lower()

        # Check for common and unique skills sections
        assert "Common Skills" in comparison
        assert "Only" in comparison

    def test_rank_candidates_single_candidate(self, ranking_engine):
        """Test ranking with a single candidate."""
        resume = ProcessedResume(
            document=ResumeDocument(
                file_path="resume.txt",
                candidate_name="Single Candidate",
                raw_text="Test resume",
                file_format="txt"
            ),
            skills=['python'],
            keywords=['python']
        )

        score = CandidateScore(
            total_score=60.0,
            keyword_match_score=60.0,
            skill_match_score=60.0,
            tfidf_similarity_score=60.0,
            matched_keywords=['python'],
            matched_skills=['python'],
            missing_skills=[]
        )

        ranked = ranking_engine.rank_candidates([resume], [score])

        assert len(ranked) == 1
        assert ranked[0].rank == 1
        assert ranked[0].confidence == 'medium'
