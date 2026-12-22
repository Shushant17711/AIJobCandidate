"""
Unit tests for the Scoring Engine module.
"""

import pytest
from src.scoring_engine import ScoringEngine
from src.models import ResumeDocument, ProcessedResume, JobDescription, CandidateScore


class TestScoringEngine:
    """Test suite for ScoringEngine class."""

    @pytest.fixture
    def engine(self):
        """Create a ScoringEngine instance for testing."""
        return ScoringEngine()

    @pytest.fixture
    def sample_resume(self):
        """Create a sample processed resume for testing."""
        doc = ResumeDocument(
            file_path="test_resume.txt",
            candidate_name="John Doe",
            raw_text="Software engineer with Python and JavaScript experience. Worked with React and Django.",
            file_format="txt"
        )
        return ProcessedResume(
            document=doc,
            skills=["Python", "JavaScript", "React", "Django"],
            keywords=["software engineer", "python",
                      "javascript", "react", "django", "experience"],
            experience_years=5
        )

    @pytest.fixture
    def sample_job_desc(self):
        """Create a sample job description for testing."""
        return JobDescription(
            raw_text="Looking for a software engineer with Python and JavaScript skills. React experience required.",
            required_skills=["Python", "JavaScript", "React"],
            keywords=["software engineer", "python",
                      "javascript", "react", "experience", "required"]
        )

    def test_calculate_keyword_match_score_exact_matches(self, engine):
        """Test keyword matching with exact matches."""
        resume_keywords = ["python", "javascript", "react", "django"]
        job_keywords = ["python", "javascript", "react"]

        score, matched = engine.calculate_keyword_match_score(
            resume_keywords, job_keywords)

        assert score == 100.0
        assert len(matched) == 3
        assert "python" in matched
        assert "javascript" in matched
        assert "react" in matched

    def test_calculate_keyword_match_score_partial_matches(self, engine):
        """Test keyword matching with partial matches."""
        resume_keywords = ["software engineer",
                           "web development", "python programming"]
        job_keywords = ["software", "web", "python"]

        score, matched = engine.calculate_keyword_match_score(
            resume_keywords, job_keywords)

        # Each job keyword is one whole word of a resume keyword: 0.7 each
        assert score == pytest.approx(70.0)
        assert len(matched) == 3

    @pytest.mark.parametrize("needs, has", [
        ("Java", "JavaScript"), ("Go", "Django"), ("Go", "MongoDB"), ("C", "Scala"), ("R", "React"),
        ("Git", "DigitalOcean"), ("SQL", "NoSQL"), ("Python", "PostgreSQL"),
    ])
    def test_names_that_share_letters_are_different_skills(self, engine, needs, has):
        score, matched, missing, _, _ = engine.calculate_skill_match_score([has], [needs])
        assert score == 0.0 and matched == [] and missing == [needs.lower()]

    def test_a_specific_skill_shows_the_general_one_but_not_the_reverse(self, engine):
        assert engine.calculate_skill_match_score(["PostgreSQL"], ["SQL"])[0] == pytest.approx(80.0)
        assert engine.calculate_skill_match_score(["SQL"], ["PostgreSQL"])[0] == 0.0

    def test_keywords_match_on_whole_words(self, engine):
        assert engine.calculate_keyword_match_score(["javascript"], ["java"])[0] == 0.0

    def test_calculate_keyword_match_score_no_matches(self, engine):
        """Test keyword matching with no matches."""
        resume_keywords = ["python", "django", "flask"]
        job_keywords = ["java", "spring", "hibernate"]

        score, matched = engine.calculate_keyword_match_score(
            resume_keywords, job_keywords)

        assert score == 0.0
        assert len(matched) == 0

    def test_calculate_keyword_match_score_empty_inputs(self, engine):
        """Test keyword matching with empty inputs."""
        score1, matched1 = engine.calculate_keyword_match_score(
            [], ["python", "java"])
        assert score1 == 0.0
        assert matched1 == []

        score2, matched2 = engine.calculate_keyword_match_score(
            ["python", "java"], [])
        assert score2 == 0.0
        assert matched2 == []

    def test_calculate_skill_match_score_all_skills_matched(self, engine):
        """Test skill matching when all required skills are present."""
        resume_skills = ["Python", "JavaScript",
                         "React", "Django", "PostgreSQL"]
        required_skills = ["Python", "JavaScript", "React"]

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills)

        assert score == 100.0
        assert len(matched) == 3
        assert len(missing) == 0
        assert "python" in matched
        assert "javascript" in matched
        assert "react" in matched
        assert len(skill_matches) == 3
        assert len(missing_critical) == 0

    def test_calculate_skill_match_score_partial_skills_matched(self, engine):
        """Test skill matching when some required skills are missing."""
        resume_skills = ["Python", "Django"]
        required_skills = ["Python", "JavaScript", "React"]

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills)

        # 1 out of 3 skills matched = 33.33%
        assert abs(score - 33.33) < 0.1
        assert len(matched) == 1
        assert len(missing) == 2
        assert "python" in matched
        assert "javascript" in missing
        assert "react" in missing
        assert len(skill_matches) == 3
        # No weights provided, so no critical skills
        assert len(missing_critical) == 0

    def test_calculate_skill_match_score_no_skills_matched(self, engine):
        """Test skill matching when no required skills are present."""
        resume_skills = ["Java", "Spring", "Hibernate"]
        required_skills = ["Python", "JavaScript", "React"]

        score, matched, missing, skill_matches, missing_critical = engine.calculate_skill_match_score(
            resume_skills, required_skills)

        assert score == 0.0
        assert len(matched) == 0
        assert len(missing) == 3
        assert len(skill_matches) == 3
        # No weights provided, so no critical skills
        assert len(missing_critical) == 0

    def test_calculate_skill_match_score_empty_inputs(self, engine):
        """Test skill matching with empty inputs."""
        score1, matched1, missing1, skill_matches1, missing_critical1 = engine.calculate_skill_match_score(
            [], ["Python", "JavaScript"])
        assert score1 == 0.0
        assert matched1 == []
        assert len(missing1) == 2
        assert skill_matches1 == []
        assert missing_critical1 == []

        score2, matched2, missing2, skill_matches2, missing_critical2 = engine.calculate_skill_match_score(
            ["Python", "JavaScript"], [])
        assert score2 == 0.0
        assert matched2 == []
        assert missing2 == []
        assert skill_matches2 == []
        assert missing_critical2 == []

    def test_calculate_tfidf_similarity_similar_texts(self, engine):
        """Test TF-IDF similarity with similar texts."""
        resume_text = "Python developer with experience in Django and Flask web frameworks"
        job_text = "Looking for Python developer with Django experience"

        score = engine.calculate_tfidf_similarity(resume_text, job_text)

        # Should have some similarity
        assert score > 0.0
        assert score <= 100.0

    def test_calculate_tfidf_similarity_dissimilar_texts(self, engine):
        """Test TF-IDF similarity with dissimilar texts."""
        resume_text = "Java developer with Spring Boot and Hibernate experience"
        job_text = "Looking for Python developer with Django and Flask experience"

        score = engine.calculate_tfidf_similarity(resume_text, job_text)

        # Should have low similarity
        assert score >= 0.0
        assert score < 50.0

    def test_calculate_tfidf_similarity_empty_inputs(self, engine):
        """Test TF-IDF similarity with empty inputs."""
        score1 = engine.calculate_tfidf_similarity("", "Some job description")
        assert score1 == 0.0

        score2 = engine.calculate_tfidf_similarity("Some resume text", "")
        assert score2 == 0.0

    def test_calculate_score_perfect_match(self, engine, sample_resume, sample_job_desc):
        """Test final score calculation with perfect match."""
        candidate_score = engine.calculate_score(
            sample_resume, sample_job_desc)

        # Verify score object structure
        assert isinstance(candidate_score, CandidateScore)
        assert 0 <= candidate_score.total_score <= 100
        assert 0 <= candidate_score.keyword_match_score <= 100
        assert 0 <= candidate_score.skill_match_score <= 100
        assert 0 <= candidate_score.tfidf_similarity_score <= 100

        # With all skills matched, should get bonus
        assert candidate_score.total_score > 80.0
        assert len(candidate_score.matched_skills) == 3
        assert len(candidate_score.missing_skills) == 0

    def test_calculate_score_partial_match(self, engine):
        """Test final score calculation with partial match."""
        doc = ResumeDocument(
            file_path="test.txt",
            candidate_name="Jane Doe",
            raw_text="Python developer with Django experience",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "Django"],
            keywords=["python", "django", "developer"],
            experience_years=3
        )

        job_desc = JobDescription(
            raw_text="Looking for a skilled Python, JavaScript, and React developer with experience in web development",
            required_skills=["Python", "JavaScript", "React"],
            keywords=["python", "javascript", "react", "developer"]
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Should have lower score due to missing skills
        assert 0 < candidate_score.total_score < 80.0
        assert len(candidate_score.matched_skills) < 3
        assert len(candidate_score.missing_skills) > 0

    def test_calculate_score_normalization(self, engine):
        """Test that final score is normalized to 0-100 range."""
        doc = ResumeDocument(
            file_path="test.txt",
            candidate_name="Test Candidate",
            raw_text="Excellent match with all required skills and keywords",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "JavaScript", "React", "Django", "PostgreSQL"],
            keywords=["python", "javascript", "react",
                      "django", "postgresql", "developer"],
            experience_years=10
        )

        job_desc = JobDescription(
            raw_text="We are looking for an experienced Python JavaScript React developer to join our team",
            required_skills=["Python", "JavaScript", "React"],
            keywords=["python", "javascript", "react", "developer"]
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Score should be clamped to 100
        assert candidate_score.total_score <= 100.0
        assert candidate_score.total_score >= 0.0

    def test_calculate_score_with_bonus(self, engine):
        """Test that bonus is applied when all required skills are present."""
        doc = ResumeDocument(
            file_path="test.txt",
            candidate_name="Test Candidate",
            raw_text="Python JavaScript React developer",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=["Python", "JavaScript", "React"],
            keywords=["python", "javascript", "react"],
            experience_years=5
        )

        job_desc = JobDescription(
            raw_text="We need a Python JavaScript React developer with strong technical skills and experience",
            required_skills=["Python", "JavaScript", "React"],
            keywords=["python", "javascript", "react"]
        )

        candidate_score = engine.calculate_score(resume, job_desc)

        # Should have no missing skills and receive bonus
        assert len(candidate_score.missing_skills) == 0
        # Total score should be high due to bonus
        assert candidate_score.total_score >= 90.0
