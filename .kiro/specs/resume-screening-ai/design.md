# Resume Screening AI - Design Document

## Overview

The Resume Screening AI is a Python-based application that uses natural language processing (spaCy) and machine learning to analyze resumes against job descriptions. The system extracts key information from text documents, calculates relevance scores, and presents ranked candidates to recruiters.

The application follows a pipeline architecture: document ingestion → text extraction → NLP processing → scoring → ranking → presentation.

## Architecture

### High-Level Architecture

```
┌─────────────────┐
│  File Uploader  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Text Extractor  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  NLP Processor  │ (spaCy)
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Scoring Engine  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Ranking Engine  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Results Display │
└─────────────────┘
```

### Technology Stack

- **Python 3.8+**: Core language
- **spaCy 3.x**: NLP processing and entity extraction
- **scikit-learn**: TF-IDF vectorization and similarity scoring
- **PyPDF2 / python-docx**: Document parsing for PDF and DOCX files
- **pandas**: Data manipulation and CSV export
- **Flask** (optional): Simple web interface for demo

## Components and Interfaces

### 1. Document Loader

**Responsibility**: Load and validate resume and job description files

**Interface**:
```python
class DocumentLoader:
    def load_resumes(self, file_paths: List[str]) -> List[ResumeDocument]
    def load_job_description(self, file_path: str) -> JobDescription
    def validate_file(self, file_path: str) -> bool
```

**Key Methods**:
- `load_resumes()`: Accepts list of file paths, returns structured resume objects
- `load_job_description()`: Loads job description text
- `validate_file()`: Checks file format and readability

### 2. Text Extractor

**Responsibility**: Extract plain text from various file formats

**Interface**:
```python
class TextExtractor:
    def extract_from_txt(self, file_path: str) -> str
    def extract_from_pdf(self, file_path: str) -> str
    def extract_from_docx(self, file_path: str) -> str
    def extract(self, file_path: str) -> str
```

**Implementation Notes**:
- Auto-detect file format based on extension
- Handle encoding issues gracefully
- Return cleaned text (remove extra whitespace, special characters)

### 3. NLP Processor

**Responsibility**: Extract entities, skills, and keywords using spaCy

**Interface**:
```python
class NLPProcessor:
    def __init__(self, model_name: str = "en_core_web_md")
    def extract_entities(self, text: str) -> Dict[str, List[str]]
    def extract_skills(self, text: str) -> List[str]
    def normalize_skills(self, skills: List[str]) -> List[str]
    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]
```

**Key Features**:
- Use spaCy's pre-trained model for entity recognition
- Custom skill extraction using pattern matching and predefined skill lists
- Skill normalization (e.g., "JS" → "JavaScript")
- Keyword extraction using noun phrases and named entities

**Skill Database**:
- Maintain a JSON file with common technical skills and their variations
- Categories: programming languages, frameworks, tools, soft skills

### 4. Scoring Engine

**Responsibility**: Calculate relevance scores for each resume

**Interface**:
```python
class ScoringEngine:
    def calculate_score(self, resume: ProcessedResume, job_desc: ProcessedJobDescription) -> CandidateScore
    def calculate_keyword_match_score(self, resume_keywords: List[str], job_keywords: List[str]) -> float
    def calculate_skill_match_score(self, resume_skills: List[str], required_skills: List[str]) -> float
    def calculate_tfidf_similarity(self, resume_text: str, job_text: str) -> float
```

**Scoring Algorithm**:
```
Total Score = (0.4 × Keyword Match) + (0.4 × Skill Match) + (0.2 × TF-IDF Similarity)

Where:
- Keyword Match: Percentage of job description keywords found in resume
- Skill Match: Percentage of required skills possessed by candidate
- TF-IDF Similarity: Cosine similarity between resume and job description vectors
```

**Score Components**:
- Exact keyword matches: Full weight
- Partial matches: 0.5 weight
- Required qualifications bonus: +10 points if all required skills present
- Final score normalized to 0-100 range

### 5. Ranking Engine

**Responsibility**: Rank candidates and generate explanations

**Interface**:
```python
class RankingEngine:
    def rank_candidates(self, scored_resumes: List[ScoredResume]) -> List[RankedCandidate]
    def generate_explanation(self, candidate: RankedCandidate, job_desc: ProcessedJobDescription) -> Explanation
    def compare_candidates(self, candidate1: RankedCandidate, candidate2: RankedCandidate) -> Comparison
```

**Explanation Generation**:
- Break down score into components
- List matched keywords and skills
- Identify missing qualifications
- Assign confidence level based on score distribution

### 6. Results Presenter

**Responsibility**: Display and export results

**Interface**:
```python
class ResultsPresenter:
    def display_rankings(self, ranked_candidates: List[RankedCandidate]) -> None
    def display_candidate_details(self, candidate: RankedCandidate) -> None
    def export_to_csv(self, ranked_candidates: List[RankedCandidate], output_path: str) -> None
```

**Display Format**:
- Console output with formatted tables
- Optional: Simple Flask web interface with HTML templates

## Data Models

### ResumeDocument
```python
@dataclass
class ResumeDocument:
    file_path: str
    candidate_name: str
    raw_text: str
    file_format: str
```

### ProcessedResume
```python
@dataclass
class ProcessedResume:
    document: ResumeDocument
    entities: Dict[str, List[str]]  # {'PERSON': [...], 'ORG': [...], 'SKILL': [...]}
    skills: List[str]
    keywords: List[str]
    experience_years: Optional[int]
```

### JobDescription
```python
@dataclass
class JobDescription:
    raw_text: str
    required_skills: List[str]
    keywords: List[str]
    entities: Dict[str, List[str]]
```

### CandidateScore
```python
@dataclass
class CandidateScore:
    total_score: float  # 0-100
    keyword_match_score: float
    skill_match_score: float
    tfidf_similarity_score: float
    matched_keywords: List[str]
    matched_skills: List[str]
    missing_skills: List[str]
```

### RankedCandidate
```python
@dataclass
class RankedCandidate:
    rank: int
    resume: ProcessedResume
    score: CandidateScore
    confidence: str  # 'low', 'medium', 'high'
    explanation: str
```

## Error Handling

### File Processing Errors
- **Invalid file format**: Log error, skip file, continue with remaining resumes
- **Corrupted file**: Display user-friendly error message with file name
- **Empty file**: Warn user and exclude from analysis

### NLP Processing Errors
- **spaCy model not found**: Provide clear installation instructions
- **Text extraction failure**: Fall back to basic text extraction, log warning
- **Entity extraction failure**: Continue with keyword-based matching only

### Scoring Errors
- **Division by zero**: Handle cases where job description has no extractable keywords
- **Invalid score range**: Clamp scores to 0-100 range

### General Error Handling Strategy
- Use try-except blocks around file I/O operations
- Log all errors with context (file name, operation, timestamp)
- Provide actionable error messages to users
- Graceful degradation: continue processing other resumes if one fails

## Testing Strategy

### Unit Tests
- Test each component independently with mock data
- Test text extraction for each file format
- Test skill normalization with known variations
- Test scoring algorithm with predefined resume-job pairs

### Integration Tests
- Test full pipeline with sample resumes and job descriptions
- Verify ranking order matches expected results
- Test error handling with invalid inputs

### Test Data
- Create 4-5 sample resumes with varying qualification levels
- Create 2-3 sample job descriptions
- Include edge cases: empty resumes, resumes with no matching skills

### Demo Preparation
- Prepare 3-4 realistic resume samples (software engineer position)
- Create a job description with clear required skills
- Expected outcome: Clear ranking with explainable differences

## Performance Considerations

- **spaCy model loading**: Load model once at startup, reuse for all documents
- **Batch processing**: Process all resumes in a single pass
- **Caching**: Cache extracted entities and keywords to avoid reprocessing
- **Target performance**: < 10 seconds for 4 resumes on standard hardware

## Future Enhancements

- Support for more file formats (HTML, RTF)
- Machine learning classifier trained on labeled resume data
- Support for multiple languages
- Integration with ATS (Applicant Tracking Systems)
- Real-time resume screening via web API
