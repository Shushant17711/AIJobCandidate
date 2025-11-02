"""
Unit tests for TextExtractor class.
"""

import unittest
import os
from pathlib import Path
import tempfile
from src.text_extractor import TextExtractor
from docx import Document
import PyPDF2


class TestTextExtractor(unittest.TestCase):
    """Test cases for TextExtractor class."""

    def setUp(self):
        """Set up test fixtures."""
        self.extractor = TextExtractor()
        self.test_dir = tempfile.mkdtemp()
        self.sample_text = "John Doe\nSoftware Engineer\n\nSkills: Python, Java, JavaScript\nExperience: 5 years"

    def tearDown(self):
        """Clean up test files."""
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)

    def test_extract_from_txt(self):
        """Test extraction from plain text file."""
        # Create sample txt file
        txt_path = os.path.join(self.test_dir, 'resume.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(self.sample_text)

        # Extract text
        result = self.extractor.extract_from_txt(txt_path)

        # Verify
        self.assertIn("John Doe", result)
        self.assertIn("Software Engineer", result)
        self.assertIn("Python", result)

    def test_extract_from_txt_with_extra_whitespace(self):
        """Test text cleaning removes extra whitespace."""
        txt_path = os.path.join(self.test_dir, 'resume_messy.txt')
        messy_text = "John  Doe\n\n\n\nSoftware   Engineer\n\n\nSkills:  Python"
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(messy_text)

        result = self.extractor.extract_from_txt(txt_path)

        # Should not have triple newlines or double spaces
        self.assertNotIn('\n\n\n', result)
        self.assertNotIn('  ', result)
        self.assertIn("John Doe", result)

    def test_extract_from_pdf(self):
        """Test extraction from PDF file."""
        # Create sample PDF file
        pdf_path = os.path.join(self.test_dir, 'resume.pdf')

        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter

        c = canvas.Canvas(pdf_path, pagesize=letter)
        c.drawString(100, 750, "John Doe")
        c.drawString(100, 730, "Software Engineer")
        c.drawString(100, 710, "Skills: Python, Java")
        c.save()

        # Extract text
        result = self.extractor.extract_from_pdf(pdf_path)

        # Verify
        self.assertIn("John Doe", result)
        self.assertIn("Software Engineer", result)

    def test_extract_from_docx(self):
        """Test extraction from DOCX file."""
        # Create sample DOCX file
        docx_path = os.path.join(self.test_dir, 'resume.docx')

        doc = Document()
        doc.add_paragraph("John Doe")
        doc.add_paragraph("Software Engineer")
        doc.add_paragraph("Skills: Python, Java, JavaScript")
        doc.save(docx_path)

        # Extract text
        result = self.extractor.extract_from_docx(docx_path)

        # Verify
        self.assertIn("John Doe", result)
        self.assertIn("Software Engineer", result)
        self.assertIn("Python", result)

    def test_extract_auto_detection_txt(self):
        """Test auto-detection for .txt files."""
        txt_path = os.path.join(self.test_dir, 'resume.txt')
        with open(txt_path, 'w', encoding='utf-8') as f:
            f.write(self.sample_text)

        result = self.extractor.extract(txt_path)

        self.assertIn("John Doe", result)

    def test_extract_auto_detection_pdf(self):
        """Test auto-detection for .pdf files."""
        pdf_path = os.path.join(self.test_dir, 'resume.pdf')

        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter

        c = canvas.Canvas(pdf_path, pagesize=letter)
        c.drawString(100, 750, "Jane Smith")
        c.save()

        result = self.extractor.extract(pdf_path)

        self.assertIn("Jane Smith", result)

    def test_extract_auto_detection_docx(self):
        """Test auto-detection for .docx files."""
        docx_path = os.path.join(self.test_dir, 'resume.docx')

        doc = Document()
        doc.add_paragraph("Bob Johnson")
        doc.save(docx_path)

        result = self.extractor.extract(docx_path)

        self.assertIn("Bob Johnson", result)

    def test_extract_file_not_found(self):
        """Test error handling for non-existent file."""
        with self.assertRaises(FileNotFoundError):
            self.extractor.extract('/nonexistent/file.txt')

    def test_extract_unsupported_format(self):
        """Test error handling for unsupported file format."""
        unsupported_path = os.path.join(self.test_dir, 'resume.xyz')
        with open(unsupported_path, 'w') as f:
            f.write("test")

        with self.assertRaises(ValueError) as context:
            self.extractor.extract(unsupported_path)

        self.assertIn("Unsupported file format", str(context.exception))

    def test_extract_corrupted_pdf(self):
        """Test error handling for corrupted PDF file."""
        corrupted_pdf = os.path.join(self.test_dir, 'corrupted.pdf')
        with open(corrupted_pdf, 'w') as f:
            f.write("This is not a valid PDF file")

        with self.assertRaises(Exception):
            self.extractor.extract_from_pdf(corrupted_pdf)

    def test_clean_text_normalizes_line_breaks(self):
        """Test that line breaks are normalized."""
        text_with_mixed_breaks = "Line1\r\nLine2\rLine3\nLine4"
        result = self.extractor._clean_text(text_with_mixed_breaks)

        # All line breaks should be \n
        self.assertNotIn('\r', result)
        self.assertEqual(result.count('\n'), 3)

    def test_clean_text_empty_string(self):
        """Test cleaning empty string."""
        result = self.extractor._clean_text("")
        self.assertEqual(result, "")


if __name__ == '__main__':
    unittest.main()
