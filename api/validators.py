"""
File validation utilities for Resume Screening API.
Provides functions to validate file extensions, sizes, and content.
"""

import os
import logging
from typing import Tuple, List, Optional
from werkzeug.datastructures import FileStorage

logger = logging.getLogger(__name__)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}

# Maximum file size in bytes (10MB)
MAX_FILE_SIZE = 10 * 1024 * 1024

# Minimum word count for job description
MIN_JOB_DESCRIPTION_WORDS = 10


def is_allowed_extension(filename: str) -> bool:
    """
    Check if file has an allowed extension.

    Args:
        filename: Name of the file to check

    Returns:
        True if extension is allowed, False otherwise
    """
    if not filename or '.' not in filename:
        return False

    extension = filename.rsplit('.', 1)[1].lower()
    return extension in ALLOWED_EXTENSIONS


def validate_file_size(file: FileStorage) -> Tuple[bool, Optional[str]]:
    """
    Validate that file size is within allowed limits.

    Args:
        file: FileStorage object from request

    Returns:
        Tuple of (is_valid, error_message)
    """
    # Seek to end to get file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)  # Reset to beginning

    if file_size > MAX_FILE_SIZE:
        size_mb = file_size / (1024 * 1024)
        max_mb = MAX_FILE_SIZE / (1024 * 1024)
        error_msg = f"File '{file.filename}' is {size_mb:.2f}MB, maximum allowed is {max_mb}MB"
        logger.warning(error_msg)
        return False, error_msg

    return True, None


def validate_file_extension(file: FileStorage) -> Tuple[bool, Optional[str]]:
    """
    Validate that file has an allowed extension.

    Args:
        file: FileStorage object from request

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not file or not file.filename:
        error_msg = "No file provided"
        return False, error_msg

    if not is_allowed_extension(file.filename):
        error_msg = f"File '{file.filename}' has unsupported extension. Allowed: {', '.join(ALLOWED_EXTENSIONS)}"
        logger.warning(error_msg)
        return False, error_msg

    return True, None


def validate_job_description_content(file_path: str) -> Tuple[bool, Optional[str]]:
    """
    Validate that job description has minimum word count.

    Args:
        file_path: Path to the job description file

    Returns:
        Tuple of (is_valid, error_message)
    """
    try:
        # Read file content
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        # Count words (split by whitespace)
        words = content.split()
        word_count = len(words)

        if word_count < MIN_JOB_DESCRIPTION_WORDS:
            error_msg = f"Job description must contain at least {MIN_JOB_DESCRIPTION_WORDS} words, found {word_count}"
            logger.warning(error_msg)
            return False, error_msg

        return True, None

    except Exception as e:
        error_msg = f"Failed to read job description file: {str(e)}"
        logger.error(error_msg)
        return False, error_msg


def validate_resume_count(resume_files: List[FileStorage], min_count: int = 3) -> Tuple[bool, Optional[str]]:
    """
    Validate that minimum number of resume files are provided.

    Args:
        resume_files: List of FileStorage objects
        min_count: Minimum required number of resumes

    Returns:
        Tuple of (is_valid, error_message)
    """
    if not resume_files or len(resume_files) < min_count:
        count = len(resume_files) if resume_files else 0
        error_msg = f"At least {min_count} resume files required, received {count}"
        logger.warning(error_msg)
        return False, error_msg

    return True, None


def format_error_response(error: str, details: Optional[List[str]] = None) -> dict:
    """
    Format error response for API.

    Args:
        error: Main error message
        details: Optional list of detailed error messages

    Returns:
        Dictionary formatted for JSON response
    """
    response = {
        'error': error,
        'message': error
    }

    if details:
        response['details'] = details

    return response


def validate_upload_request(job_description: FileStorage,
                            resume_files: List[FileStorage]) -> Tuple[bool, List[str]]:
    """
    Validate complete upload request with all files.

    Args:
        job_description: Job description FileStorage object
        resume_files: List of resume FileStorage objects

    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []

    # Validate job description exists
    if not job_description:
        errors.append("Job description file is required")
    else:
        # Validate job description extension
        is_valid, error_msg = validate_file_extension(job_description)
        if not is_valid:
            errors.append(error_msg)

        # Validate job description size
        is_valid, error_msg = validate_file_size(job_description)
        if not is_valid:
            errors.append(error_msg)

    # Validate resume count
    is_valid, error_msg = validate_resume_count(resume_files)
    if not is_valid:
        errors.append(error_msg)
    else:
        # Validate each resume file
        for resume_file in resume_files:
            # Validate extension
            is_valid, error_msg = validate_file_extension(resume_file)
            if not is_valid:
                errors.append(error_msg)
                continue

            # Validate size
            is_valid, error_msg = validate_file_size(resume_file)
            if not is_valid:
                errors.append(error_msg)

    return len(errors) == 0, errors
