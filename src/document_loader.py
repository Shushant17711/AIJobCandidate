"""
Document loader module for Resume Screening AI.
Handles loading and validation of resume and job description files.
"""

import os
from pathlib import Path
from typing import List
from src.models import ResumeDocument, JobDescription
from src.text_extractor import TextExtractor


class DocumentLoader:
    """Loads and validates resume and job description documents."""

    def __init__(self):
        """Initialize the document loader with a text extractor."""
        self.text_extractor = TextExtractor()
        self.supported_formats = ['.txt', '.pdf', '.docx']

    def validate_file(self, file_path: str) -> bool:
        """
        Validate that a file exists and has a supported format.

        Args:
            file_path: Path to the file to validate

        Returns:
            True if file is valid, False otherwise

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
        """
        path = Path(file_path)

        # Check if file exists
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        # Check if it's a file (not a directory)
        if not path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")

        # Check file format
        extension = path.suffix.lower()
        if extension not in self.supported_formats:
            raise ValueError(
                f"Unsupported file format: {extension}. "
                f"Supported formats: {', '.join(self.supported_formats)}"
            )

        return True

    def load_resumes(self, file_paths: List[str]) -> List[ResumeDocument]:
        """
        Load multiple resume files and return structured resume documents.

        Args:
            file_paths: List of paths to resume files

        Returns:
            List of ResumeDocument objects

        Raises:
            ValueError: If file_paths is empty or contains invalid files
            FileNotFoundError: If any file doesn't exist
        """
        if not file_paths:
            raise ValueError(
                "file_paths cannot be empty. At least one resume file is required.")

        if len(file_paths) < 3:
            raise ValueError(
                f"At least 3 resume files are required (Requirement 1.2). "
                f"Provided: {len(file_paths)}"
            )

        resumes = []
        errors = []

        for file_path in file_paths:
            try:
                # Validate the file
                self.validate_file(file_path)

                # Extract text from the file
                raw_text = self.text_extractor.extract(file_path)

                # Check if extracted text is empty
                if not raw_text or not raw_text.strip():
                    errors.append(
                        f"File '{file_path}' is empty or contains no extractable text")
                    continue

                # Extract candidate name from filename (remove extension)
                path = Path(file_path)
                candidate_name = path.stem.replace(
                    '_', ' ').replace('-', ' ').title()

                # Get file format
                file_format = path.suffix.lower().lstrip('.')

                # Create ResumeDocument
                resume_doc = ResumeDocument(
                    file_path=file_path,
                    candidate_name=candidate_name,
                    raw_text=raw_text,
                    file_format=file_format
                )

                resumes.append(resume_doc)

            except FileNotFoundError as e:
                errors.append(f"File not found: {file_path}")
            except ValueError as e:
                errors.append(f"Invalid file '{file_path}': {str(e)}")
            except Exception as e:
                errors.append(f"Error loading '{file_path}': {str(e)}")

        # If there were errors, raise an exception with all error messages
        if errors:
            error_message = "Failed to load some resume files:\n" + \
                "\n".join(f"  - {err}" for err in errors)
            if not resumes:
                # All files failed
                raise ValueError(error_message)
            else:
                # Some files succeeded, log warning but continue
                print(f"Warning: {error_message}")

        return resumes

    def load_job_description(self, file_path: str) -> JobDescription:
        """
        Load a job description file and return a structured job description object.

        Args:
            file_path: Path to the job description file

        Returns:
            JobDescription object

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported or content is invalid
        """
        try:
            # Validate the file
            self.validate_file(file_path)

            # Extract text from the file
            raw_text = self.text_extractor.extract(file_path)

            # Check if extracted text is empty
            if not raw_text or not raw_text.strip():
                raise ValueError(
                    f"Job description file '{file_path}' is empty or contains no extractable text"
                )

            # Create JobDescription (validation happens in __post_init__)
            job_desc = JobDescription(raw_text=raw_text)

            return job_desc

        except FileNotFoundError:
            raise FileNotFoundError(
                f"Job description file not found: {file_path}"
            )
        except ValueError as e:
            raise ValueError(
                f"Invalid job description file '{file_path}': {str(e)}"
            )
        except Exception as e:
            raise Exception(
                f"Error loading job description from '{file_path}': {str(e)}"
            )
