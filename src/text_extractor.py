"""
Text extraction module for Resume Screening AI.
Handles extraction of text from various file formats (txt, pdf, docx).
"""

import re
from pathlib import Path
from typing import Optional
import PyPDF2
from docx import Document


class TextExtractor:
    """Extracts and cleans text from various document formats."""

    def extract_from_txt(self, file_path: str) -> str:
        """
        Extract text from a plain text file.

        Args:
            file_path: Path to the text file

        Returns:
            Extracted and cleaned text

        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file cannot be read
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            return self._clean_text(text)
        except UnicodeDecodeError:
            # Try with different encoding
            with open(file_path, 'r', encoding='latin-1') as f:
                text = f.read()
            return self._clean_text(text)

    def extract_from_pdf(self, file_path: str) -> str:
        """
        Extract text from a PDF file using PyPDF2.

        Args:
            file_path: Path to the PDF file

        Returns:
            Extracted and cleaned text

        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file cannot be read
        """
        text_parts = []

        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)

            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        full_text = '\n'.join(text_parts)
        return self._clean_text(full_text)

    def extract_from_docx(self, file_path: str) -> str:
        """
        Extract text from a DOCX file using python-docx.

        Args:
            file_path: Path to the DOCX file

        Returns:
            Extracted and cleaned text

        Raises:
            FileNotFoundError: If file doesn't exist
            IOError: If file cannot be read
        """
        doc = Document(file_path)
        text_parts = []

        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        full_text = '\n'.join(text_parts)
        return self._clean_text(full_text)

    def extract(self, file_path: str) -> str:
        """
        Extract text from a file with auto-detection based on file extension.

        Args:
            file_path: Path to the file

        Returns:
            Extracted and cleaned text

        Raises:
            FileNotFoundError: If file doesn't exist
            ValueError: If file format is not supported
            IOError: If file cannot be read
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        extension = path.suffix.lower()

        if extension == '.txt':
            return self.extract_from_txt(file_path)
        elif extension == '.pdf':
            return self.extract_from_pdf(file_path)
        elif extension == '.docx':
            return self.extract_from_docx(file_path)
        else:
            raise ValueError(
                f"Unsupported file format: {extension}. Supported formats: .txt, .pdf, .docx")

    def _clean_text(self, text: str) -> str:
        """
        Clean extracted text by removing extra whitespace and normalizing line breaks.

        Args:
            text: Raw extracted text

        Returns:
            Cleaned text
        """
        if not text:
            return ""

        # Normalize line breaks (convert \r\n and \r to \n)
        text = text.replace('\r\n', '\n').replace('\r', '\n')

        # Remove multiple consecutive blank lines (keep max 2 newlines)
        text = re.sub(r'\n{3,}', '\n\n', text)

        # Remove extra spaces (multiple spaces to single space)
        text = re.sub(r' +', ' ', text)

        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)

        # Remove leading and trailing whitespace from entire text
        text = text.strip()

        return text
