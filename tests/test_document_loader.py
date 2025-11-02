"""
Unit tests for the DocumentLoader class.
Tests file validation, resume loading, and error handling.
"""

import pytest
import os
import tempfile
from pathlib import Path
from src.document_loader import DocumentLoader
from src.models import ResumeDocument, JobDescription


class TestDocumentLoader:
    """Test suite for DocumentLoader class."""

    @pytest.fixture
    def loader(self):
        """Create a DocumentLoader instance for testing."""
        return DocumentLoader()

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for test files."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def sample_resume_txt(self, temp_dir):
        """Create a sample text resume file."""
        file_path = os.path.join(temp_dir, "john_doe.txt")
        content = """
        John Doe
        Software Engineer
        
        Experience:
        - 5 years of Python development
        - Expert in Django and Flask
        - Strong problem-solving skills
        
        Education:
        BS in Computer Science
        """
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path

    @pytest.fixture
    def sample_job_description(self, temp_dir):
        """Create a sample job description file."""
        file_path = os.path.join(temp_dir, "job_description.txt")
        content = """
        We are looking for a Senior Software Engineer with strong Python skills.
        Must have experience with web frameworks like Django or Flask.
        """
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path

    @pytest.fixture
    def empty_file(self, temp_dir):
        """Create an empty file."""
        file_path = os.path.join(temp_dir, "empty.txt")
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write("")
        return file_path

    @pytest.fixture
    def multiple_resumes(self, temp_dir):
        """Create multiple resume files for batch testing."""
        resumes = []
        for i, name in enumerate(["alice_smith", "bob_jones", "carol_white"], 1):
            file_path = os.path.join(temp_dir, f"{name}.txt")
            content = f"""
            {name.replace('_', ' ').title()}
            Software Developer
            
            Experience: {i + 2} years in software development
            Skills: Python, JavaScript, SQL
            """
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            resumes.append(file_path)
        return resumes

    # Test validate_file method
    def test_validate_file_valid_txt(self, loader, sample_resume_txt):
        """Test validation of a valid .txt file."""
        assert loader.validate_file(sample_resume_txt) is True

    def test_validate_file_nonexistent(self, loader):
        """Test validation fails for non-existent file."""
        with pytest.raises(FileNotFoundError, match="File not found"):
            loader.validate_file("nonexistent_file.txt")

    def test_validate_file_unsupported_format(self, loader, temp_dir):
        """Test validation fails for unsupported file format."""
        unsupported_file = os.path.join(temp_dir, "test.xyz")
        with open(unsupported_file, 'w') as f:
            f.write("test content")

        with pytest.raises(ValueError, match="Unsupported file format"):
            loader.validate_file(unsupported_file)

    def test_validate_file_directory(self, loader, temp_dir):
        """Test validation fails when path is a directory."""
        with pytest.raises(ValueError, match="Path is not a file"):
            loader.validate_file(temp_dir)

    # Test load_resumes method
    def test_load_resumes_success(self, loader, multiple_resumes):
        """Test successfully loading multiple resume files."""
        resumes = loader.load_resumes(multiple_resumes)

        assert len(resumes) == 3
        assert all(isinstance(r, ResumeDocument) for r in resumes)
        assert resumes[0].candidate_name == "Alice Smith"
        assert resumes[1].candidate_name == "Bob Jones"
        assert resumes[2].candidate_name == "Carol White"
        assert all(r.file_format == "txt" for r in resumes)
        assert all(len(r.raw_text) > 0 for r in resumes)

    def test_load_resumes_empty_list(self, loader):
        """Test loading resumes fails with empty file list."""
        with pytest.raises(ValueError, match="file_paths cannot be empty"):
            loader.load_resumes([])

    def test_load_resumes_less_than_minimum(self, loader, sample_resume_txt):
        """Test loading resumes fails with less than 3 files (Requirement 1.2)."""
        with pytest.raises(ValueError, match="At least 3 resume files are required"):
            loader.load_resumes([sample_resume_txt])

    def test_load_resumes_with_nonexistent_file(self, loader, multiple_resumes, capsys):
        """Test loading resumes with one non-existent file continues with valid files."""
        invalid_list = multiple_resumes + ["nonexistent.txt"]

        # Should succeed with valid files and print warning
        resumes = loader.load_resumes(invalid_list)

        # Should have loaded the 3 valid resumes
        assert len(resumes) == 3

        # Should have printed a warning
        captured = capsys.readouterr()
        assert "Warning" in captured.out
        assert "nonexistent.txt" in captured.out

    def test_load_resumes_all_invalid(self, loader):
        """Test loading resumes fails when all files are invalid."""
        invalid_files = ["fake1.txt", "fake2.txt", "fake3.txt"]

        with pytest.raises(ValueError, match="Failed to load some resume files"):
            loader.load_resumes(invalid_files)

    def test_load_resumes_with_empty_file(self, loader, multiple_resumes, empty_file, capsys):
        """Test loading resumes with one empty file continues with valid files."""
        files_with_empty = multiple_resumes + [empty_file]

        # Should succeed with valid files and print warning
        resumes = loader.load_resumes(files_with_empty)

        # Should have loaded the 3 valid resumes
        assert len(resumes) == 3

        # Should have printed a warning about empty file
        captured = capsys.readouterr()
        assert "Warning" in captured.out
        assert "empty" in captured.out.lower()

    # Test load_job_description method
    def test_load_job_description_success(self, loader, sample_job_description):
        """Test successfully loading a job description."""
        job_desc = loader.load_job_description(sample_job_description)

        assert isinstance(job_desc, JobDescription)
        assert len(job_desc.raw_text) > 0
        assert "Python" in job_desc.raw_text

    def test_load_job_description_nonexistent(self, loader):
        """Test loading job description fails for non-existent file."""
        with pytest.raises(FileNotFoundError, match="Job description file not found"):
            loader.load_job_description("nonexistent_job.txt")

    def test_load_job_description_empty_file(self, loader, empty_file):
        """Test loading job description fails for empty file."""
        with pytest.raises(ValueError, match="empty or contains no extractable text"):
            loader.load_job_description(empty_file)

    def test_load_job_description_too_short(self, loader, temp_dir):
        """Test loading job description fails when content is too short (< 10 words)."""
        short_file = os.path.join(temp_dir, "short_job.txt")
        with open(short_file, 'w', encoding='utf-8') as f:
            f.write("Python developer needed")  # Only 3 words

        with pytest.raises(ValueError, match="must contain at least 10 words"):
            loader.load_job_description(short_file)

    def test_load_job_description_unsupported_format(self, loader, temp_dir):
        """Test loading job description fails for unsupported format."""
        unsupported_file = os.path.join(temp_dir, "job.xyz")
        with open(unsupported_file, 'w') as f:
            f.write("This is a job description with more than ten words here")

        with pytest.raises(ValueError, match="Unsupported file format"):
            loader.load_job_description(unsupported_file)

    # Test error message quality
    def test_error_message_contains_filename(self, loader):
        """Test that error messages include the problematic filename."""
        filename = "missing_resume.txt"
        try:
            loader.validate_file(filename)
        except FileNotFoundError as e:
            assert filename in str(e)

    def test_error_message_for_invalid_format(self, loader, temp_dir):
        """Test that error messages clearly indicate unsupported format."""
        invalid_file = os.path.join(temp_dir, "test.xyz")
        with open(invalid_file, 'w') as f:
            f.write("content")

        try:
            loader.validate_file(invalid_file)
        except ValueError as e:
            assert "Unsupported file format" in str(e)
            assert ".xyz" in str(e)
