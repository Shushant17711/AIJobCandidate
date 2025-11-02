"""
Unit tests for the ResultsPresenter class.
"""

import os
import csv
import tempfile
import pytest
from src.results_presenter import ResultsPresenter
from src.models import (
    ResumeDocument,
    ProcessedResume,
    CandidateScore,
    RankedCandidate
)


@pytest.fixture
def sample_candidates():
    """Create sample ranked candidates for testing."""
    # Create first candidate (high score)
    doc1 = ResumeDocument(
        file_path="resume1.txt",
        candidate_name="Alice Johnson",
        raw_text="Experienced Python developer with 5 years experience.",
        file_format="txt"
    )
    resume1 = ProcessedResume(
        document=doc1,
        entities={'PERSON': ['Alice Johnson'], 'ORG': ['TechCorp']},
        skills=['Python', 'Django', 'PostgreSQL'],
        keywords=['python', 'django', 'api', 'testing', 'agile'],
        experience_years=5
    )
    score1 = CandidateScore(
        total_score=85.5,
        keyword_match_score=90.0,
        skill_match_score=85.0,
        tfidf_similarity_score=80.0,
        matched_keywords=['python', 'django',
                          'api', 'testing', 'agile', 'backend'],
        matched_skills=['Python', 'Django', 'PostgreSQL'],
        missing_skills=['React']
    )
    candidate1 = RankedCandidate(
        rank=1,
        resume=resume1,
        score=score1,
        confidence='high',
        explanation="Top candidate"
    )

    # Create second candidate (medium score)
    doc2 = ResumeDocument(
        file_path="resume2.txt",
        candidate_name="Bob Smith",
        raw_text="Junior developer with JavaScript skills.",
        file_format="txt"
    )
    resume2 = ProcessedResume(
        document=doc2,
        entities={'PERSON': ['Bob Smith']},
        skills=['JavaScript', 'React'],
        keywords=['javascript', 'react', 'html', 'css'],
        experience_years=2
    )
    score2 = CandidateScore(
        total_score=62.0,
        keyword_match_score=60.0,
        skill_match_score=65.0,
        tfidf_similarity_score=60.0,
        matched_keywords=['javascript', 'react', 'html', 'css'],
        matched_skills=['JavaScript', 'React'],
        missing_skills=['Python', 'Django', 'PostgreSQL']
    )
    candidate2 = RankedCandidate(
        rank=2,
        resume=resume2,
        score=score2,
        confidence='medium',
        explanation="Good candidate"
    )

    # Create third candidate (low score)
    doc3 = ResumeDocument(
        file_path="resume3.txt",
        candidate_name="Charlie Brown",
        raw_text="Entry level developer.",
        file_format="txt"
    )
    resume3 = ProcessedResume(
        document=doc3,
        entities={'PERSON': ['Charlie Brown']},
        skills=['HTML', 'CSS'],
        keywords=['html', 'css'],
        experience_years=0
    )
    score3 = CandidateScore(
        total_score=35.0,
        keyword_match_score=30.0,
        skill_match_score=40.0,
        tfidf_similarity_score=35.0,
        matched_keywords=['html', 'css'],
        matched_skills=['HTML'],
        missing_skills=['Python', 'Django',
                        'PostgreSQL', 'JavaScript', 'React']
    )
    candidate3 = RankedCandidate(
        rank=3,
        resume=resume3,
        score=score3,
        confidence='low',
        explanation="Needs more experience"
    )

    return [candidate1, candidate2, candidate3]


class TestResultsPresenter:
    """Test suite for ResultsPresenter class."""

    def test_initialization(self):
        """Test ResultsPresenter initialization."""
        presenter = ResultsPresenter(use_colors=False)
        assert presenter.use_colors is False
        assert presenter._colors_available is False

        presenter_with_colors = ResultsPresenter(use_colors=True)
        assert presenter_with_colors.use_colors is True

    def test_display_rankings_empty_list(self, capsys):
        """Test display_rankings with empty candidate list."""
        presenter = ResultsPresenter(use_colors=False)
        presenter.display_rankings([])

        captured = capsys.readouterr()
        assert "No candidates to display" in captured.out

    def test_display_rankings_with_candidates(self, sample_candidates, capsys):
        """Test display_rankings with sample candidates."""
        presenter = ResultsPresenter(use_colors=False)
        presenter.display_rankings(sample_candidates)

        captured = capsys.readouterr()
        output = captured.out

        # Check header is present
        assert "CANDIDATE RANKINGS" in output

        # Check all candidates are displayed
        assert "Alice Johnson" in output
        assert "Bob Smith" in output
        assert "Charlie Brown" in output

        # Check scores are displayed
        assert "85.5" in output
        assert "62.0" in output
        assert "35.0" in output

        # Check confidence levels
        assert "HIGH" in output
        assert "MEDIUM" in output
        assert "LOW" in output

        # Check total count
        assert "Total candidates: 3" in output

    def test_display_candidate_details(self, sample_candidates, capsys):
        """Test display_candidate_details with a sample candidate."""
        presenter = ResultsPresenter(use_colors=False)
        candidate = sample_candidates[0]  # Alice Johnson

        presenter.display_candidate_details(candidate)

        captured = capsys.readouterr()
        output = captured.out

        # Check candidate name and rank
        assert "Alice Johnson" in output
        assert "Rank: #1" in output

        # Check score information
        assert "Overall Score: 85.5/100" in output
        assert "Confidence Level: HIGH" in output

        # Check score breakdown
        assert "Keyword Match Score: 90.0/100" in output
        assert "Skill Match Score: 85.0/100" in output
        assert "Content Similarity Score: 80.0/100" in output

        # Check matched keywords
        assert "python" in output
        assert "django" in output

        # Check matched skills
        assert "Python" in output
        assert "Django" in output
        assert "PostgreSQL" in output

        # Check missing skills
        assert "React" in output

        # Check experience
        assert "Years of Experience: 5" in output

    def test_export_to_csv_success(self, sample_candidates):
        """Test successful CSV export."""
        presenter = ResultsPresenter(use_colors=False)

        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp:
            tmp_path = tmp.name

        try:
            # Export to CSV
            presenter.export_to_csv(sample_candidates, tmp_path)

            # Verify file exists
            assert os.path.exists(tmp_path)

            # Read and verify CSV content
            with open(tmp_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                rows = list(reader)

                # Check number of rows
                assert len(rows) == 3

                # Check first candidate data
                assert rows[0]['Rank'] == '1'
                assert rows[0]['Candidate Name'] == 'Alice Johnson'
                assert rows[0]['Overall Score'] == '85.50'
                assert rows[0]['Confidence Level'] == 'HIGH'
                assert 'Python' in rows[0]['Matched Skills']
                assert 'React' in rows[0]['Missing Skills']
                assert rows[0]['Experience Years'] == '5'

                # Check second candidate
                assert rows[1]['Rank'] == '2'
                assert rows[1]['Candidate Name'] == 'Bob Smith'
                assert rows[1]['Overall Score'] == '62.00'

                # Check third candidate
                assert rows[2]['Rank'] == '3'
                assert rows[2]['Candidate Name'] == 'Charlie Brown'
                assert rows[2]['Overall Score'] == '35.00'

        finally:
            # Clean up
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_export_to_csv_empty_list(self):
        """Test CSV export with empty candidate list raises error."""
        presenter = ResultsPresenter(use_colors=False)

        with pytest.raises(ValueError, match="Cannot export empty candidate list"):
            presenter.export_to_csv([], "output.csv")

    def test_export_to_csv_invalid_path(self, sample_candidates):
        """Test CSV export with invalid path raises IOError."""
        presenter = ResultsPresenter(use_colors=False)

        # Use an invalid path (directory that doesn't exist)
        invalid_path = "/nonexistent/directory/output.csv"

        with pytest.raises(IOError, match="Failed to write CSV file"):
            presenter.export_to_csv(sample_candidates, invalid_path)

    def test_csv_export_format(self, sample_candidates):
        """Test CSV export has correct format and headers."""
        presenter = ResultsPresenter(use_colors=False)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv') as tmp:
            tmp_path = tmp.name

        try:
            presenter.export_to_csv(sample_candidates, tmp_path)

            with open(tmp_path, 'r', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile)
                headers = next(reader)

                # Verify all expected headers are present
                expected_headers = [
                    'Rank',
                    'Candidate Name',
                    'Overall Score',
                    'Confidence Level',
                    'Keyword Match Score',
                    'Skill Match Score',
                    'TF-IDF Similarity Score',
                    'Matched Keywords',
                    'Matched Skills',
                    'Missing Skills',
                    'Experience Years'
                ]

                assert headers == expected_headers

        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_colorize_without_colors(self):
        """Test colorize method when colors are disabled."""
        presenter = ResultsPresenter(use_colors=False)
        text = "Test text"

        # Should return plain text when colors are disabled
        result = presenter._colorize(text, 'green')
        assert result == text

    def test_display_rankings_truncates_long_names(self, capsys):
        """Test that long candidate names are truncated in rankings display."""
        # Create candidate with very long name
        doc = ResumeDocument(
            file_path="resume.txt",
            candidate_name="A" * 50,  # Very long name
            raw_text="Test resume",
            file_format="txt"
        )
        resume = ProcessedResume(
            document=doc,
            skills=[],
            keywords=[],
        )
        score = CandidateScore(
            total_score=75.0,
            keyword_match_score=75.0,
            skill_match_score=75.0,
            tfidf_similarity_score=75.0
        )
        candidate = RankedCandidate(
            rank=1,
            resume=resume,
            score=score,
            confidence='high'
        )

        presenter = ResultsPresenter(use_colors=False)
        presenter.display_rankings([candidate])

        captured = capsys.readouterr()
        # Name should be truncated to 24 characters in the output
        assert "A" * 24 in captured.out
