# Resume Screening AI

An AI-powered resume screening system that analyzes candidate resumes and ranks them based on their relevance to a given job description using natural language processing and machine learning.

## Features

- Supports multiple file formats (TXT, PDF, DOCX)
- Extracts skills, experience, and qualifications from resumes
- Scores candidates based on job description matching
- Provides ranked list with detailed explanations
- Exports results to CSV format

## Requirements

- Python 3.8 or higher
- pip (Python package manager)

## Installation

1. Clone or download this repository

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows:
     ```bash
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. Install required dependencies:
```bash
pip install -r requirements.txt
```

5. Download the spaCy language model:
```bash
python -m spacy download en_core_web_md
```

## Project Structure

```
resume-screening-ai/
├── src/                    # Source code
├── data/                   # Data files and sample resumes
├── tests/                  # Unit tests
├── models/                 # Saved models and skill database
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Usage

### Basic Usage

Run the resume screening system from the command line:

```bash
python src/main.py --resumes data/sample_resumes/*.txt --job data/sample_job_description.txt
```

### Command Line Arguments

- `--resumes` or `-r`: Path(s) to resume files (supports wildcards)
- `--job` or `-j`: Path to job description file
- `--output` or `-o`: (Optional) Path to save CSV results (default: results.csv)
- `--top` or `-t`: (Optional) Number of top candidates to display in detail (default: 3)

### Example Commands

**Screen multiple resumes:**
```bash
python src/main.py -r data/sample_resumes/resume1.txt data/sample_resumes/resume2.txt -j data/sample_job_description.txt
```

**Using wildcards to process all resumes in a folder:**
```bash
python src/main.py -r data/sample_resumes/*.txt -j data/sample_job_description.txt
```

**Specify custom output file:**
```bash
python src/main.py -r data/sample_resumes/*.txt -j data/sample_job_description.txt -o my_results.csv
```

**Show top 5 candidates in detail:**
```bash
python src/main.py -r data/sample_resumes/*.txt -j data/sample_job_description.txt -t 5
```

### Sample Data

The project includes sample data for testing:
- `data/sample_resumes/`: Contains example resume files
- `data/sample_job_description.txt`: Sample job description for a software engineer position
- `data/skills.json`: Database of technical skills and their variations

Try the system with sample data:
```bash
python src/main.py -r data/sample_resumes/*.txt -j data/sample_job_description.txt
```

## Troubleshooting

### spaCy Model Not Found

**Error:** `OSError: [E050] Can't find model 'en_core_web_md'`

**Solution:** Download the required spaCy language model:
```bash
python -m spacy download en_core_web_md
```

If the download fails, try:
```bash
pip install https://github.com/explosion/spacy-models/releases/download/en_core_web_md-3.7.0/en_core_web_md-3.7.0-py3-none-any.whl
```

### Installation Issues

**Problem:** `pip install` fails with dependency errors

**Solution:**
1. Ensure you're using Python 3.8 or higher:
   ```bash
   python --version
   ```
2. Upgrade pip:
   ```bash
   python -m pip install --upgrade pip
   ```
3. Try installing dependencies one at a time to identify the problematic package

**Problem:** Virtual environment activation fails on Windows

**Solution:** If you get a script execution policy error, run PowerShell as Administrator and execute:
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### File Format Issues

**Problem:** PDF files not processing correctly

**Solution:**
- Ensure PDFs are text-based (not scanned images)
- Try converting the PDF to TXT format if issues persist
- Check that the PDF is not password-protected or encrypted

**Problem:** DOCX files fail to load

**Solution:**
- Verify the file is a valid .docx format (not .doc)
- Try opening and re-saving the file in Microsoft Word or LibreOffice
- Ensure the file is not corrupted

**Problem:** "File not found" errors

**Solution:**
- Use absolute paths or ensure you're running the command from the project root directory
- Check file paths for typos
- On Windows, use forward slashes (/) or escaped backslashes (\\\\) in paths

### Runtime Errors

**Problem:** `ModuleNotFoundError` when running the application

**Solution:**
- Ensure your virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`
- Verify you're running Python from the correct environment

**Problem:** Low scores for all candidates

**Solution:**
- Check that the job description contains clear skill requirements
- Ensure the job description has at least 10 words (requirement validation)
- Verify that resume files contain actual content and are not empty

**Problem:** Application runs slowly

**Solution:**
- First run is slower due to spaCy model loading (this is normal)
- Ensure you have at least 4GB of RAM available
- For large batches (>20 resumes), consider processing in smaller groups
- Close other memory-intensive applications

### Output Issues

**Problem:** CSV export fails

**Solution:**
- Ensure you have write permissions in the output directory
- Check that the output file is not already open in another application
- Specify a different output path using the `--output` flag

**Problem:** Console output is garbled or unreadable

**Solution:**
- On Windows, try running: `chcp 65001` before executing the script
- Ensure your terminal supports UTF-8 encoding

### Common Questions

**Q: How many resumes can I process at once?**
A: The system can handle dozens of resumes, but performance depends on your hardware. For optimal performance, process 10-20 resumes at a time.

**Q: Can I use my own skills database?**
A: Yes! Edit `data/skills.json` to add or modify skills and their variations.

**Q: What if a resume has no matching skills?**
A: The system will still process it and assign a score based on keyword matching and text similarity. The candidate will likely rank lower.

**Q: How accurate is the ranking?**
A: The system provides a good initial screening, but human review is still recommended for final decisions. Use the confidence levels and explanations to guide your review.

### Still Having Issues?

If you encounter other problems:
1. Check that all files in `requirements.txt` are installed: `pip list`
2. Verify Python version compatibility: `python --version` (should be 3.8+)
3. Try running with sample data first to isolate the issue
4. Check the console output for specific error messages

## Web UI

The Resume Screening AI includes a modern web-based user interface for easy access through a browser.

### Features

- Drag-and-drop file upload
- Real-time progress tracking
- Interactive results dashboard
- CSV export functionality
- Responsive design for mobile and desktop

### Quick Start (Development)

**Backend:**
```bash
python run_api.py
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

Access the application at http://localhost:3000

### Production Deployment

For production deployment instructions, see:
- **[DEPLOYMENT.md](DEPLOYMENT.md)** - Complete deployment guide for traditional servers
- **[DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)** - Docker and container deployment
- **[PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md)** - Pre-deployment checklist

## Development

To run tests:
```bash
pytest tests/
```

## License

This project is for educational and demonstration purposes.
