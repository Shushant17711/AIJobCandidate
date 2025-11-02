# Resume Screening AI - Complete Project Documentation

## Table of Contents
1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
3. [Technology Stack](#technology-stack)
4. [Core Components](#core-components)
5. [How It Works - Step by Step](#how-it-works---step-by-step)
6. [Key Features](#key-features)
7. [Algorithms & Techniques](#algorithms--techniques)
8. [API Endpoints](#api-endpoints)
9. [Database & Data Files](#database--data-files)
10. [Deployment](#deployment)
11. [Testing](#testing)
12. [Common Interview Questions & Answers](#common-interview-questions--answers)

---

## Project Overview

**Project Name:** Resume Screening AI  
**Purpose:** An AI-powered web application that automatically screens and ranks job candidates by analyzing their resumes against a job description.

**Problem Statement:**  
Manual resume screening is time-consuming and subjective. HR teams need to review hundreds of resumes for a single position, which is inefficient and prone to human bias.

**Solution:**  
An automated system that uses Natural Language Processing (NLP) and Machine Learning to:
- Extract skills, experience, and qualifications from resumes
- Match candidates against job requirements
- Rank candidates objectively based on relevance scores
- Provide detailed explanations for each ranking

**Target Users:**
- HR professionals and recruiters
- Hiring managers
- Talent acquisition teams
- Small to medium businesses without dedicated HR departments

---

## System Architecture

### High-Level Architecture

```
┌─────────────────┐
│   Web Browser   │
│   (Frontend)    │
└────────┬────────┘
         │ HTTP/REST
         ▼
┌─────────────────┐
│  Flask API      │
│  (Backend)      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  NLP Pipeline   │
│  (Processing)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Scoring &      │
│  Ranking Engine │
└─────────────────┘
```

### Three-Tier Architecture

1. **Presentation Layer (Frontend)**
   - React 19 with TypeScript
   - Vite for build tooling
   - Tailwind CSS for styling
   - Framer Motion for animations

2. **Application Layer (Backend)**
   - Flask REST API
   - Session management
   - File upload handling
   - Background processing with threading

3. **Processing Layer (NLP & ML)**
   - spaCy for NLP
   - scikit-learn for TF-IDF similarity
   - Custom scoring algorithms
   - Skill normalization and synonym matching

---

## Technology Stack

### Backend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| Python | 3.8+ | Core programming language |
| Flask | 3.0.0+ | Web framework for REST API |
| spaCy | 3.0.0+ | NLP library for text processing |
| scikit-learn | 1.0.0+ | Machine learning algorithms (TF-IDF) |
| PyPDF2 | 3.0.0+ | PDF file parsing |
| python-docx | 0.8.11+ | DOCX file parsing |
| pandas | 1.3.0+ | Data manipulation and CSV export |
| Gunicorn | 21.2.0+ | Production WSGI server |
| Flask-CORS | 4.0.0+ | Cross-Origin Resource Sharing |

### Frontend Technologies

| Technology | Version | Purpose |
|------------|---------|---------|
| React | 19.1.1 | UI framework |
| TypeScript | 5.9.3 | Type-safe JavaScript |
| Vite | 7.1.7 | Build tool and dev server |
| Tailwind CSS | 4.1.16 | Utility-first CSS framework |
| Framer Motion | 12.23.24 | Animation library |
| Axios | 1.13.1 | HTTP client for API calls |
| React Dropzone | 14.3.8 | File upload component |

### DevOps & Deployment

| Technology | Purpose |
|------------|---------|
| Docker | Containerization |
| Docker Compose | Multi-container orchestration |
| Nginx | Reverse proxy and static file serving |
| GitHub Actions | CI/CD pipeline |

---

## Core Components

### 1. Document Loader (`src/document_loader.py`)

**Purpose:** Loads and validates resume and job description files.

**Key Functions:**
- `load_resumes(file_paths)` - Loads multiple resume files
- `load_job_description(file_path)` - Loads job description
- `validate_file(file_path)` - Validates file format and existence

**Supported Formats:** TXT, PDF, DOCX

**Validation Rules:**
- Minimum 3 resumes required
- Job description must have at least 10 words
- Files must exist and be readable
- Only supported formats allowed


### 2. Text Extractor (`src/text_extractor.py`)

**Purpose:** Extracts raw text from different file formats.

**How it works:**
- **TXT files:** Direct file reading with UTF-8 encoding
- **PDF files:** Uses PyPDF2 to extract text from all pages
- **DOCX files:** Uses python-docx to extract paragraphs

**Error Handling:** Gracefully handles corrupted files and encoding issues

### 3. NLP Processor (`src/nlp_processor.py`)

**Purpose:** Core NLP processing using spaCy for entity and skill extraction.

**Key Functions:**

1. **`extract_entities(text)`**
   - Extracts named entities: PERSON, ORG (organizations), GPE (locations), DATE
   - Uses spaCy's pre-trained model `en_core_web_md`
   - Returns dictionary mapping entity types to lists of entities

2. **`extract_skills(text)`**
   - Matches skills from a comprehensive skills database (1400+ skills)
   - Uses regex patterns with word boundaries
   - Handles multi-word skills and special characters (C++, .NET, etc.)
   - Prevents overlapping matches

3. **`extract_skills_with_context(text)`**
   - Enhanced skill extraction that looks for skill sections
   - Identifies sections like "Technical Skills:", "Technologies:", etc.
   - More aggressive extraction in identified skill sections

4. **`normalize_skills(skills)`**
   - Converts skill variations to canonical forms
   - Example: "js" → "JavaScript", "py" → "Python"
   - Uses SkillNormalizer with comprehensive mapping

5. **`extract_keywords(text, top_n=20)`**
   - Extracts important keywords using noun phrases
   - Filters out stop words and very short words
   - Returns top N keywords by frequency

6. **`extract_experience_years(text)`**
   - Finds years of experience using regex patterns
   - Patterns: "5 years of experience", "5+ years", etc.
   - Returns maximum years found (likely total experience)

7. **`detect_skill_proficiencies(text, skills)`**
   - Detects proficiency level for each skill
   - Levels: beginner, intermediate, expert
   - Uses ProficiencyDetector for context analysis

**spaCy Model:** `en_core_web_md` (medium-sized English model with word vectors)


### 4. Skill Normalizer (`src/skill_normalizer.py`)

**Purpose:** Normalizes skill variations to canonical forms.

**How it works:**
- Loads skills database from `data/skills.json`
- Creates bidirectional mapping: variation → canonical name
- Example mappings:
  - "js", "javascript", "ecmascript" → "JavaScript"
  - "py", "python3", "python 3" → "Python"
  - "k8s", "kubernetes" → "Kubernetes"

**Key Functions:**
- `normalize(skill)` - Converts single skill to canonical form
- `normalize_list(skills)` - Normalizes list and removes duplicates
- `is_known_skill(skill)` - Checks if skill exists in database

**Database Structure:** 10+ categories with 1400+ skills total
- programming_languages (30+ languages)
- frameworks (50+ frameworks)
- databases (25+ databases)
- cloud_platforms (13+ platforms)
- devops_tools (40+ tools)
- testing_tools (25+ tools)
- methodologies (13+ methodologies)
- soft_skills (17+ skills)
- data_science (14+ skills)
- security (14+ skills)
- mobile_development (10+ skills)
- web_technologies (20+ technologies)
- design_tools (12+ tools)
- other_tools (25+ tools)

### 5. Synonym Manager (`src/synonym_manager.py`)

**Purpose:** Manages skill synonym relationships for better matching.

**How it works:**
- Loads synonym groups from `data/synonyms.json`
- Creates bidirectional lookup: any variation → primary skill
- O(1) lookup performance using hash maps

**Key Functions:**
- `get_primary_skill(skill)` - Gets canonical name for a skill
- `are_synonyms(skill1, skill2)` - Checks if two skills are synonyms
- `get_all_synonyms(skill)` - Gets all variations of a skill
- `reload_synonyms()` - Hot-reloads configuration without restart

**Example Synonym Groups:**
- Primary: "JavaScript" → Synonyms: ["js", "ecmascript", "es6"]
- Primary: "Machine Learning" → Synonyms: ["ml", "machine-learning"]


### 6. Proficiency Detector (`src/proficiency_detector.py`)

**Purpose:** Detects skill proficiency levels from resume context.

**Detection Methods:**

1. **Explicit Keywords:**
   - Expert: "expert", "advanced", "proficient", "mastery"
   - Intermediate: "intermediate", "experienced", "solid"
   - Beginner: "beginner", "basic", "familiar", "learning"

2. **Years of Experience:**
   - Expert: 5+ years
   - Intermediate: 2-4 years
   - Beginner: 0-1 years

3. **Action Verbs:**
   - Expert verbs: "led", "architected", "designed", "mentored"
   - Beginner verbs: "assisted", "supported", "learned", "helped"

**Context Window:** 100 characters before and after skill mention

**Proficiency Bonuses:**
- Expert: +20% score boost
- Intermediate: 0% (baseline)
- Beginner: 0% (no penalty, but no bonus)

**Key Functions:**
- `detect_proficiency(text, skill)` - Main detection function
- `detect_from_context(context)` - Detects from keywords
- `detect_from_years(years)` - Infers from experience years
- `get_proficiency_bonus(level)` - Returns score multiplier

### 7. Importance Weight Analyzer (`src/importance_weight_analyzer.py`)

**Purpose:** Assigns importance weights to skills based on job description context.

**Detection Indicators:**

1. **Critical Skills (weight 0.8-1.0):**
   - Keywords: "required", "must have", "essential", "critical", "mandatory"
   - These skills are deal-breakers for the position

2. **Preferred Skills (weight 0.3-0.6):**
   - Keywords: "preferred", "nice to have", "bonus", "plus", "desired"
   - These skills are good to have but not essential

3. **Default Skills (weight 0.5):**
   - Skills mentioned without specific indicators
   - Standard importance level

**Context Window:** 50 characters before and after skill mention

**Key Functions:**
- `analyze_job_description(text, skills)` - Analyzes all skills
- `detect_importance_indicators(text, skill)` - Detects indicators for one skill
- `get_default_weights(skills)` - Returns default weights from config

**Example:**
```
Job Description: "Must have Python experience. JavaScript is preferred."
Result: Python = 0.9 (critical), JavaScript = 0.4 (preferred)
```


### 8. Scoring Engine (`src/scoring_engine.py`)

**Purpose:** Calculates relevance scores between resumes and job descriptions.

**Scoring Formula:**
```
Total Score = (Keyword Score × 0.4) + (Skill Score × 0.4) + (TF-IDF Score × 0.2) + Bonus
```

**Component Breakdown:**

1. **Keyword Match Score (40% weight)**
   - Compares resume keywords with job keywords
   - Exact match: 100% credit
   - Partial match (substring): 70% credit
   - Word overlap: 50-80% credit based on overlap ratio
   - Formula: (matched_keywords / total_job_keywords) × 100

2. **Skill Match Score (40% weight)**
   - Most important component
   - Uses importance weights and proficiency bonuses
   - Formula for each skill:
     ```
     skill_score = base_match × importance_weight × (1 + proficiency_bonus)
     ```
   - Supports exact matches, synonym matches, and fuzzy matches
   - Identifies missing critical skills (weight > 0.7)

3. **TF-IDF Similarity Score (20% weight)**
   - Uses scikit-learn's TfidfVectorizer
   - Calculates cosine similarity between resume and job description
   - Measures overall content similarity
   - Range: 0-100

4. **All Skills Bonus (+10 points)**
   - Applied when candidate has ALL required skills
   - Rewards complete skill coverage

**Final Score:** Clamped to 0-100 range

**Key Functions:**
- `calculate_score(resume, job_desc)` - Main scoring function
- `calculate_keyword_match_score()` - Keyword matching
- `calculate_skill_match_score()` - Skill matching with weights
- `calculate_tfidf_similarity()` - Content similarity

**Example Calculation:**
```
Keyword Score: 75/100
Skill Score: 85/100 (with importance weights and proficiency bonuses)
TF-IDF Score: 60/100
Bonus: +10 (all skills present)

Total = (75 × 0.4) + (85 × 0.4) + (60 × 0.2) + 10
      = 30 + 34 + 12 + 10
      = 86/100
```


### 9. Ranking Engine (`src/ranking_engine.py`)

**Purpose:** Ranks candidates and generates explanations.

**Confidence Levels:**
- **High (>75 score):** Strong match, highly recommended
- **Medium (50-75 score):** Good match, worth considering
- **Low (<50 score):** Weak match, may not be suitable

**Key Functions:**

1. **`rank_candidates(resumes, scores)`**
   - Sorts candidates by total score (descending)
   - Assigns ranks (1, 2, 3, ...)
   - Assigns confidence levels

2. **`generate_explanation(candidate, job_desc)`**
   - Creates human-readable explanation
   - Includes: rank, score breakdown, matched/missing skills
   - Shows top matched keywords

3. **`compare_candidates(candidate1, candidate2)`**
   - Side-by-side comparison of two candidates
   - Highlights unique skills and differences
   - Shows score component differences

**Explanation Format:**
```
Rank #1 - John Doe
Overall Score: 86.5/100
Confidence Level: HIGH

Score Breakdown:
  • Keyword Match: 75.0/100
  • Skill Match: 85.0/100
  • Content Similarity: 60.0/100

Matched Skills (8): Python, JavaScript, React, Node.js, ...
Missing Skills (2): Kubernetes, GraphQL
```

### 10. Session Manager (`api/session_manager.py`)

**Purpose:** Manages user sessions and file uploads.

**Session Structure:**
```python
{
    'session_id': 'unique-uuid',
    'status': 'uploaded' | 'processing' | 'completed' | 'error',
    'progress': 0-100,
    'current_step': 'Processing resumes...',
    'current_resume': 'john_doe.pdf',
    'processed_count': 5,
    'total_count': 10,
    'files': {
        'job_description': '/path/to/job.txt',
        'resumes': ['/path/to/resume1.pdf', ...]
    },
    'results': [...],  # Ranked candidates
    'error': None,
    'created_at': timestamp
}
```

**Key Functions:**
- `create_session()` - Creates new session with UUID
- `get_session(session_id)` - Retrieves session data
- `update_progress(session_id, progress, step)` - Updates progress
- `set_results(session_id, results)` - Stores final results
- `cleanup_old_sessions()` - Removes expired sessions (>1 hour)

**Session Lifecycle:**
1. Created on file upload
2. Updated during processing (progress tracking)
3. Completed with results
4. Auto-deleted after 1 hour


---

## How It Works - Step by Step

### Complete Processing Pipeline

**Step 1: File Upload (Frontend → Backend)**
1. User drags and drops files in the web interface
2. Frontend validates files (format, size, count)
3. Files sent to `/api/upload` endpoint via multipart/form-data
4. Backend validates files and creates session
5. Files saved to `uploads/{session_id}/` directory
6. Session ID returned to frontend

**Step 2: Start Screening (Frontend → Backend)**
1. Frontend sends session ID to `/api/screen` endpoint
2. Backend validates session exists
3. Background thread spawned for processing
4. Immediate response returned (non-blocking)
5. Frontend starts polling `/api/status/{session_id}`

**Step 3: Background Processing (Backend)**

**3.1 Initialize Components (Progress: 0-5%)**
```python
document_loader = DocumentLoader()
nlp_processor = NLPProcessor()
scoring_engine = ScoringEngine()
ranking_engine = RankingEngine()
```

**3.2 Load Documents (Progress: 5-15%)**
```python
# Load all resume files
resume_documents = document_loader.load_resumes(resume_paths)

# Load job description
job_description = document_loader.load_job_description(job_desc_path)
```

**3.3 Process Job Description (Progress: 15-25%)**
```python
# Extract keywords
job_description.keywords = nlp_processor.extract_keywords(job_text, top_n=20)

# Extract entities (companies, locations, etc.)
job_description.entities = nlp_processor.extract_entities(job_text)

# Extract and normalize skills
job_skills = nlp_processor.extract_skills_with_context(job_text)
job_description.required_skills = nlp_processor.normalize_skills(job_skills)

# Analyze importance weights
importance_analyzer = ImportanceWeightAnalyzer()
job_description.skill_weights = importance_analyzer.analyze_job_description(
    job_text, 
    job_description.required_skills
)
```

**3.4 Process Each Resume (Progress: 25-60%)**
```python
for resume_doc in resume_documents:
    # Extract entities
    entities = nlp_processor.extract_entities(resume_text)
    
    # Extract and normalize skills
    resume_skills = nlp_processor.extract_skills_with_context(resume_text)
    normalized_skills = nlp_processor.normalize_skills(resume_skills)
    
    # Extract keywords
    keywords = nlp_processor.extract_keywords(resume_text, top_n=20)
    
    # Extract experience years
    experience_years = nlp_processor.extract_experience_years(resume_text)
    
    # Detect skill proficiencies
    skill_proficiencies = nlp_processor.detect_skill_proficiencies(
        resume_text, 
        normalized_skills
    )
    
    # Create ProcessedResume object
    processed_resume = ProcessedResume(...)
```


**3.5 Calculate Scores (Progress: 60-75%)**
```python
for processed_resume in processed_resumes:
    # Calculate comprehensive score
    score = scoring_engine.calculate_score(
        processed_resume,
        job_description
    )
    # Score includes: keyword match, skill match, TF-IDF similarity
    candidate_scores.append(score)
```

**3.6 Rank Candidates (Progress: 75-90%)**
```python
# Sort by score and assign ranks
ranked_candidates = ranking_engine.rank_candidates(
    processed_resumes,
    candidate_scores
)

# Generate explanations for each candidate
for candidate in ranked_candidates:
    candidate.explanation = ranking_engine.generate_explanation(
        candidate,
        job_description
    )
```

**3.7 Store Results (Progress: 90-100%)**
```python
# Store results in session
session_manager.set_results(session_id, ranked_candidates)

# Update session status to 'completed'
session_manager.update_session(session_id, {'status': 'completed'})
```

**Step 4: Retrieve Results (Frontend)**
1. Frontend polls `/api/status/{session_id}` every 1 second
2. When status becomes 'completed', fetch results
3. Call `/api/results/{session_id}` to get ranked candidates
4. Display results in interactive dashboard

**Step 5: Export Results (Optional)**
1. User clicks "Export CSV" button
2. Frontend calls `/api/export/{session_id}`
3. Backend generates CSV file with all candidate data
4. File downloaded to user's computer

---

## Key Features

### 1. Multi-Format Support
- **TXT:** Plain text resumes
- **PDF:** Portable Document Format (most common)
- **DOCX:** Microsoft Word documents

### 2. Intelligent Skill Matching
- **1400+ skills** in database across 14 categories
- **Synonym detection:** "js" matches "JavaScript"
- **Fuzzy matching:** "react.js" matches "React"
- **Context-aware extraction:** Finds skills in "Skills" sections

### 3. Importance Weighting
- **Critical skills** (must-have): Higher weight (0.8-1.0)
- **Preferred skills** (nice-to-have): Lower weight (0.3-0.6)
- **Automatic detection** from job description context

### 4. Proficiency Detection
- **Expert level:** 5+ years or "expert" keywords
- **Intermediate level:** 2-4 years or "experienced" keywords
- **Beginner level:** 0-1 years or "learning" keywords
- **Score bonus:** +20% for expert-level skills


### 5. Real-Time Progress Tracking
- **Progress bar:** Shows 0-100% completion
- **Current step:** "Processing resumes...", "Calculating scores..."
- **Resume counter:** "Processing 5/10 resumes"
- **Current file:** Shows which resume is being processed

### 6. Comprehensive Scoring
- **Three components:** Keywords (40%), Skills (40%), Content similarity (20%)
- **Weighted scoring:** Important skills count more
- **Bonus points:** +10 for having all required skills
- **Normalized:** Final score always 0-100

### 7. Detailed Explanations
- **Score breakdown:** Shows each component's contribution
- **Matched skills:** Lists all skills found in resume
- **Missing skills:** Highlights gaps in candidate's profile
- **Confidence level:** High/Medium/Low based on score

### 8. Interactive Results Dashboard
- **Sortable table:** Sort by rank, score, or name
- **Expandable cards:** Click to see detailed breakdown
- **Comparison mode:** Compare two candidates side-by-side
- **CSV export:** Download results for offline analysis

### 9. Session Management
- **Unique sessions:** Each upload gets a unique ID
- **Auto-cleanup:** Old sessions deleted after 1 hour
- **Concurrent processing:** Multiple users can use simultaneously
- **Error recovery:** Graceful handling of failures

### 10. Responsive Design
- **Mobile-friendly:** Works on phones and tablets
- **Drag-and-drop:** Easy file upload
- **Smooth animations:** Professional user experience
- **Dark mode ready:** Modern UI design

---

## Algorithms & Techniques

### 1. TF-IDF (Term Frequency-Inverse Document Frequency)

**What it is:**
A statistical measure that evaluates how important a word is to a document in a collection of documents.

**Formula:**
```
TF-IDF(word, document) = TF(word, document) × IDF(word)

TF(word, document) = (Number of times word appears in document) / (Total words in document)

IDF(word) = log(Total number of documents / Number of documents containing word)
```

**How we use it:**
- Compare resume text with job description text
- Calculate cosine similarity between TF-IDF vectors
- Measures overall content similarity (20% of total score)

**Example:**
```
Job Description: "Python developer needed for web applications"
Resume: "Experienced Python developer with web development skills"

Common important words: "Python", "developer", "web"
TF-IDF similarity: High (around 70-80%)
```


### 2. Named Entity Recognition (NER)

**What it is:**
NLP technique to identify and classify named entities in text.

**Entity Types We Extract:**
- **PERSON:** Candidate names, references
- **ORG:** Companies, organizations (Google, Microsoft)
- **GPE:** Locations (New York, London)
- **DATE:** Time periods, dates

**How it works:**
```python
doc = nlp(text)  # spaCy processes the text
for entity in doc.ents:
    if entity.label_ == 'ORG':
        companies.append(entity.text)
```

**Example:**
```
Text: "Worked at Google in New York from 2020 to 2023"
Entities:
  - ORG: Google
  - GPE: New York
  - DATE: 2020, 2023
```

### 3. Cosine Similarity

**What it is:**
Measures similarity between two vectors by calculating the cosine of the angle between them.

**Formula:**
```
cosine_similarity(A, B) = (A · B) / (||A|| × ||B||)

Where:
  A · B = dot product of vectors A and B
  ||A|| = magnitude (length) of vector A
  ||B|| = magnitude (length) of vector B
```

**Range:** -1 to 1 (we use 0 to 1)
- 1 = identical vectors
- 0 = orthogonal (no similarity)

**How we use it:**
- Convert resume and job description to TF-IDF vectors
- Calculate cosine similarity
- Higher similarity = better match

**Example:**
```
Job Description Vector: [0.5, 0.3, 0.8, 0.1]
Resume Vector:          [0.4, 0.4, 0.7, 0.2]

Cosine Similarity: 0.95 (very similar)
```

### 4. Regular Expressions (Regex)

**What it is:**
Pattern matching technique for finding specific text patterns.

**Our Use Cases:**

1. **Skill Extraction:**
```python
pattern = r'\b' + re.escape(skill) + r'\b'
# Matches "Python" but not "Pythonic"
```

2. **Experience Years:**
```python
pattern = r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)'
# Matches: "5 years of experience", "3+ years", "10 yrs experience"
```

3. **Proficiency Keywords:**
```python
pattern = r'\bexpert\b|\badvanced\b|\bproficient\b'
# Matches: "expert in Python", "advanced JavaScript"
```


### 5. Keyword Extraction

**Techniques Used:**

1. **Noun Phrase Extraction:**
   - Uses spaCy's noun chunks
   - Extracts multi-word phrases: "machine learning", "web development"

2. **Named Entity Extraction:**
   - Extracts important entities as keywords
   - Filters out dates, numbers, percentages

3. **Frequency Analysis:**
   - Counts keyword occurrences
   - Returns top N most frequent keywords

**Example:**
```
Text: "Python developer with machine learning experience in data science"
Keywords: ["python developer", "machine learning", "data science", "experience"]
```

### 6. Skill Normalization

**What it is:**
Converting skill variations to a standard canonical form.

**Mapping Structure:**
```python
{
    "javascript": "JavaScript",
    "js": "JavaScript",
    "ecmascript": "JavaScript",
    "es6": "JavaScript"
}
```

**Benefits:**
- Consistent skill matching
- Handles abbreviations and variations
- Reduces false negatives

**Example:**
```
Input: ["js", "python3", "react.js", "k8s"]
Output: ["JavaScript", "Python", "React", "Kubernetes"]
```

### 7. Weighted Scoring Algorithm

**Formula:**
```
For each skill:
  base_score = 1.0 if matched, 0.8 if fuzzy match, 0.0 if missing
  importance_weight = 0.3 to 1.0 (from job description analysis)
  proficiency_bonus = 0.0 to 0.2 (from resume analysis)
  
  final_skill_score = base_score × importance_weight × (1 + proficiency_bonus)

Total Skill Score = (sum of all final_skill_scores) / (sum of all importance_weights) × 100
```

**Example:**
```
Job requires: Python (weight 0.9), JavaScript (weight 0.5)
Resume has: Python (expert), JavaScript (intermediate)

Python score = 1.0 × 0.9 × (1 + 0.2) = 1.08
JavaScript score = 1.0 × 0.5 × (1 + 0.0) = 0.5

Total = (1.08 + 0.5) / (0.9 + 0.5) × 100 = 112.9 / 1.4 × 100 = 80.6/100
```

---

## API Endpoints

### 1. POST /api/upload

**Purpose:** Upload job description and resume files

**Request:**
- Content-Type: multipart/form-data
- Body:
  - `jobDescription`: File (single)
  - `resumes`: File[] (multiple, minimum 3)

**Response (200 OK):**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "jobDescriptionName": "job_description.txt",
  "resumeCount": 5,
  "resumeNames": ["john_doe.pdf", "jane_smith.docx", ...]
}
```

**Validation:**
- Job description required
- Minimum 3 resumes required
- Supported formats: .txt, .pdf, .docx
- Max file size: 10MB per file
- Job description must have at least 10 words


### 2. POST /api/screen

**Purpose:** Start the screening process

**Request:**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000"
}
```

**Response (200 OK):**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "message": "Screening started"
}
```

**Process:**
- Validates session exists
- Spawns background thread for processing
- Returns immediately (non-blocking)
- Client should poll /api/status for progress

### 3. GET /api/status/:sessionId

**Purpose:** Get current processing status and progress

**Response (200 OK):**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "progress": 45,
  "currentStep": "Processing resumes with NLP",
  "currentResume": "john_doe.pdf",
  "processedCount": 3,
  "totalCount": 5,
  "error": null
}
```

**Status Values:**
- `uploaded`: Files uploaded, not yet processing
- `processing`: Currently processing
- `completed`: Processing finished successfully
- `error`: Processing failed

**Polling Strategy:**
- Poll every 1 second
- Stop when status is 'completed' or 'error'

### 4. GET /api/results/:sessionId

**Purpose:** Get screening results for completed session

**Response (200 OK):**
```json
{
  "sessionId": "550e8400-e29b-41d4-a716-446655440000",
  "candidates": [
    {
      "rank": 1,
      "candidateName": "John Doe",
      "totalScore": 86.5,
      "confidence": "high",
      "keywordScore": 75.0,
      "skillScore": 85.0,
      "tfidfScore": 60.0,
      "matchedKeywords": ["python", "machine learning", "data science"],
      "matchedSkills": ["Python", "JavaScript", "React", "Node.js"],
      "missingSkills": ["Kubernetes", "GraphQL"],
      "experienceYears": 5,
      "explanation": "Rank #1 - John Doe\nOverall Score: 86.5/100..."
    }
  ]
}
```

**Error (400 Bad Request):**
```json
{
  "error": "Session not completed",
  "message": "Session status is 'processing'. Results are only available for completed sessions."
}
```


### 5. GET /api/export/:sessionId

**Purpose:** Export results as CSV file

**Response (200 OK):**
- Content-Type: text/csv
- Content-Disposition: attachment; filename="screening_results_2024-11-01.csv"
- Body: CSV file content

**CSV Format:**
```csv
Rank,Candidate Name,Total Score,Confidence,Keyword Score,Skill Score,TF-IDF Score,Matched Skills,Missing Skills,Experience Years
1,John Doe,86.5,high,75.0,85.0,60.0,"Python,JavaScript,React","Kubernetes,GraphQL",5
2,Jane Smith,78.2,high,70.0,80.0,55.0,"Python,React,Docker","JavaScript,AWS",3
```

### 6. GET /health

**Purpose:** Health check endpoint for monitoring

**Response (200 OK):**
```json
{
  "status": "healthy"
}
```

**Use Cases:**
- Docker health checks
- Load balancer health monitoring
- Uptime monitoring services

---

## Database & Data Files

### 1. skills.json (1448 lines)

**Location:** `data/skills.json`

**Structure:**
```json
{
  "programming_languages": {
    "Python": ["python", "py", "python3"],
    "JavaScript": ["javascript", "js", "ecmascript", "es6"]
  },
  "frameworks": {
    "React": ["react", "reactjs", "react.js"],
    "Django": ["django", "django rest framework"]
  },
  "databases": {
    "MongoDB": ["mongodb", "mongo", "mongo db"],
    "PostgreSQL": ["postgresql", "postgres", "psql"]
  }
}
```

**Categories (14 total):**
1. programming_languages (30+ skills)
2. frameworks (50+ skills)
3. databases (25+ skills)
4. cloud_platforms (13+ skills)
5. aws_services (20+ skills)
6. devops_tools (40+ skills)
7. testing_tools (25+ skills)
8. methodologies (13+ skills)
9. soft_skills (17+ skills)
10. data_science (14+ skills)
11. security (14+ skills)
12. mobile_development (10+ skills)
13. web_technologies (20+ skills)
14. design_tools (12+ skills)
15. other_tools (25+ skills)

**Total:** 1400+ skills with variations


### 2. synonyms.json

**Location:** `data/synonyms.json`

**Structure:**
```json
{
  "synonym_groups": [
    {
      "primary": "JavaScript",
      "synonyms": ["js", "ecmascript", "es6", "es2015"]
    },
    {
      "primary": "Machine Learning",
      "synonyms": ["ml", "machine-learning", "ML"]
    }
  ]
}
```

**Purpose:**
- Enhanced skill matching
- Handles abbreviations and variations
- Bidirectional lookup (any variation → primary)

### 3. default_weights.json

**Location:** `data/default_weights.json`

**Structure:**
```json
{
  "skill_weights": {
    "Python": 0.7,
    "JavaScript": 0.6,
    "React": 0.5,
    "Docker": 0.4,
    "_comment": "Weights range from 0.0 to 1.0"
  }
}
```

**Purpose:**
- Fallback weights when context analysis fails
- Common skill importance levels
- Industry-standard priorities

### 4. Session Storage (In-Memory)

**Structure:**
```python
sessions = {
    "session-id-1": {
        "status": "completed",
        "progress": 100,
        "files": {...},
        "results": [...],
        "created_at": timestamp
    }
}
```

**Characteristics:**
- In-memory storage (not persistent)
- Auto-cleanup after 1 hour
- Thread-safe with locks
- Fast access (O(1) lookup)

**Why In-Memory?**
- Fast performance
- No database setup required
- Temporary data (sessions expire)
- Suitable for stateless deployments

---

## Deployment

### Development Mode

**Backend:**
```bash
# Activate virtual environment
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_md

# Run Flask development server
python run_api.py
# Server runs on http://localhost:5000
```

**Frontend:**
```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
# Server runs on http://localhost:3000
```


### Production Deployment (Docker)

**Build and Run:**
```bash
# Build Docker image
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f
```

**Docker Architecture:**

1. **Multi-Stage Build:**
   - Stage 1: Build React frontend (Node.js)
   - Stage 2: Python backend + built frontend

2. **Services:**
   - `app`: Flask + Gunicorn (port 8000)
   - `nginx`: Reverse proxy + static files (port 80/443)

3. **Volumes:**
   - `uploads`: Persistent storage for uploaded files

**Environment Variables:**
```bash
# .env file
SECRET_KEY=your-secret-key-here
CORS_ORIGINS=https://yourdomain.com
GUNICORN_WORKERS=4
LOG_LEVEL=WARNING
```

**Nginx Configuration:**
- Serves static files (frontend)
- Proxies API requests to Flask
- SSL/TLS termination
- Gzip compression
- Security headers

### Production Checklist

**Before Deployment:**
- [ ] Set SECRET_KEY environment variable
- [ ] Configure CORS_ORIGINS
- [ ] Set up SSL certificates
- [ ] Configure firewall rules
- [ ] Set up monitoring (health checks)
- [ ] Configure log aggregation
- [ ] Set up backup strategy
- [ ] Test with production data
- [ ] Load testing
- [ ] Security audit

**Monitoring:**
- Health check endpoint: `/health`
- Docker health checks every 30 seconds
- Log aggregation (stdout/stderr)
- Resource monitoring (CPU, memory)

---

## Testing

### Backend Tests

**Location:** `tests/`

**Test Categories:**

1. **Unit Tests:**
   - Document loader tests
   - NLP processor tests
   - Scoring engine tests
   - Ranking engine tests

2. **Integration Tests:**
   - API endpoint tests
   - End-to-end pipeline tests

**Run Tests:**
```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test file
pytest tests/test_nlp_processor.py
```

### Frontend Tests

**Location:** `frontend/src/`

**Test Types:**

1. **Unit Tests (Vitest):**
   - Component tests
   - Utility function tests
   - API client tests

2. **E2E Tests (Cypress):**
   - User flow tests
   - File upload tests
   - Results display tests

**Run Tests:**
```bash
cd frontend

# Unit tests
npm run test

# E2E tests
npm run cypress
```


---

## Common Interview Questions & Answers

### General Questions

**Q1: What is the purpose of this project?**

**A:** This project is an AI-powered resume screening system that automates the candidate evaluation process. It analyzes resumes against job descriptions using Natural Language Processing and Machine Learning to rank candidates objectively. The system helps HR teams save time by automatically screening hundreds of resumes and identifying the best matches based on skills, experience, and qualifications.

**Q2: What technologies did you use and why?**

**A:** 
- **Backend:** Python with Flask for the REST API because Python has excellent NLP libraries like spaCy
- **NLP:** spaCy for entity recognition and text processing - it's fast and accurate
- **ML:** scikit-learn for TF-IDF similarity calculations
- **Frontend:** React with TypeScript for type safety and better developer experience
- **Styling:** Tailwind CSS for rapid UI development
- **Deployment:** Docker for containerization and easy deployment

**Q3: How does the scoring algorithm work?**

**A:** The scoring algorithm has three main components:

1. **Keyword Matching (40%):** Compares keywords from the resume with job description keywords
2. **Skill Matching (40%):** Matches technical skills with importance weighting - critical skills count more
3. **TF-IDF Similarity (20%):** Measures overall content similarity using cosine similarity

The final score is a weighted sum of these three components, plus a bonus if the candidate has all required skills. This gives us a score from 0-100.

**Q4: What is TF-IDF and how do you use it?**

**A:** TF-IDF stands for Term Frequency-Inverse Document Frequency. It's a statistical measure that evaluates how important a word is to a document.

- **TF (Term Frequency):** How often a word appears in a document
- **IDF (Inverse Document Frequency):** How rare or common a word is across all documents

We use it to convert the resume and job description into numerical vectors, then calculate cosine similarity between them. This tells us how similar the overall content is, which accounts for 20% of the final score.

**Q5: How do you handle different file formats (PDF, DOCX, TXT)?**

**A:** We have a TextExtractor component that handles each format differently:
- **TXT files:** Direct file reading with UTF-8 encoding
- **PDF files:** Use PyPDF2 library to extract text from all pages
- **DOCX files:** Use python-docx library to extract paragraphs

All formats are converted to plain text before processing, so the rest of the pipeline works the same way regardless of the original format.


### Technical Questions

**Q6: What is spaCy and why did you choose it?**

**A:** spaCy is an industrial-strength Natural Language Processing library for Python. I chose it because:
- **Fast:** Written in Cython, optimized for production use
- **Accurate:** Pre-trained models with high accuracy
- **Easy to use:** Simple API for common NLP tasks
- **Well-documented:** Excellent documentation and community support
- **Pre-trained models:** Includes models for entity recognition, POS tagging, etc.

We use the `en_core_web_md` model which includes word vectors for semantic similarity.

**Q7: How do you extract skills from resumes?**

**A:** We use a multi-step approach:

1. **Database Matching:** We have a database of 1400+ skills with variations (e.g., "js" → "JavaScript")
2. **Regex Patterns:** Use word boundaries to match skills in text
3. **Context-Aware Extraction:** Look for skill sections like "Technical Skills:", "Technologies:"
4. **Normalization:** Convert all variations to canonical forms
5. **Synonym Matching:** Handle abbreviations and alternative names

This combination gives us high accuracy in skill detection.

**Q8: What is skill normalization and why is it important?**

**A:** Skill normalization is converting different variations of a skill to a standard canonical form. For example:
- "js", "javascript", "ecmascript", "es6" → "JavaScript"
- "py", "python3", "python 3" → "Python"
- "k8s", "kubernetes" → "Kubernetes"

It's important because:
- **Consistency:** All skills are represented the same way
- **Better Matching:** "js" in resume matches "JavaScript" in job description
- **Reduces False Negatives:** Don't miss matches due to different naming
- **Cleaner Results:** Easier to read and understand

**Q9: How do you handle importance weighting of skills?**

**A:** We analyze the job description context around each skill mention:

1. **Critical Skills (weight 0.8-1.0):** Look for keywords like "required", "must have", "essential"
2. **Preferred Skills (weight 0.3-0.6):** Look for keywords like "preferred", "nice to have", "bonus"
3. **Default Skills (weight 0.5):** Skills mentioned without specific indicators

We use a context window of 50 characters before and after the skill mention to find these indicators. This ensures that critical skills have more impact on the final score.

**Q10: What is proficiency detection and how does it work?**

**A:** Proficiency detection determines the skill level (beginner, intermediate, expert) from resume context. We use three methods:

1. **Explicit Keywords:**
   - Expert: "expert", "advanced", "proficient"
   - Intermediate: "experienced", "solid"
   - Beginner: "basic", "familiar", "learning"

2. **Years of Experience:**
   - Expert: 5+ years
   - Intermediate: 2-4 years
   - Beginner: 0-1 years

3. **Action Verbs:**
   - Expert: "led", "architected", "designed"
   - Beginner: "assisted", "supported", "learned"

Expert-level skills get a +20% score bonus, which rewards candidates with deeper expertise.


### Architecture Questions

**Q11: Explain the system architecture.**

**A:** The system follows a three-tier architecture:

1. **Presentation Layer (Frontend):**
   - React SPA with TypeScript
   - Handles user interactions, file uploads, progress tracking
   - Communicates with backend via REST API

2. **Application Layer (Backend):**
   - Flask REST API with 6 main endpoints
   - Session management for tracking processing state
   - Background threading for non-blocking processing
   - File upload handling and validation

3. **Processing Layer (NLP & ML):**
   - Document loading and text extraction
   - NLP processing with spaCy
   - Scoring engine with weighted algorithms
   - Ranking engine with explanation generation

The layers are loosely coupled, making the system modular and maintainable.

**Q12: How do you handle concurrent users?**

**A:** We use several strategies:

1. **Session-Based Architecture:** Each user gets a unique session ID
2. **Thread-Safe Session Manager:** Uses locks to prevent race conditions
3. **Background Processing:** Each screening runs in a separate thread
4. **Stateless API:** No shared state between requests
5. **In-Memory Storage:** Fast session lookup with O(1) complexity

In production, we use Gunicorn with multiple worker processes to handle concurrent requests efficiently.

**Q13: Why did you use in-memory storage instead of a database?**

**A:** Several reasons:

1. **Performance:** In-memory access is much faster than database queries
2. **Simplicity:** No database setup or maintenance required
3. **Temporary Data:** Sessions expire after 1 hour, no need for persistence
4. **Stateless:** Suitable for containerized deployments
5. **Auto-Cleanup:** Easy to implement session expiration

For a production system with longer session lifetimes, we could migrate to Redis or a database.

**Q14: How does the background processing work?**

**A:** When a user starts screening:

1. API endpoint validates the request
2. Spawns a new Python thread for processing
3. Returns immediately with session ID (non-blocking)
4. Thread runs the entire NLP pipeline
5. Updates session progress at each step
6. Stores results when complete

The frontend polls the status endpoint every second to track progress. This keeps the UI responsive while processing happens in the background.

**Q15: How do you ensure the system is scalable?**

**A:** Several design decisions support scalability:

1. **Stateless API:** Can run multiple instances behind a load balancer
2. **Docker Containers:** Easy horizontal scaling
3. **Background Processing:** Non-blocking, handles multiple requests
4. **Efficient Algorithms:** O(1) lookups, optimized regex patterns
5. **Resource Management:** Auto-cleanup of old sessions
6. **Caching:** spaCy model loaded once and reused

For very high load, we could add a message queue (RabbitMQ, Celery) for distributed processing.


### Implementation Questions

**Q16: What challenges did you face and how did you solve them?**

**A:** Main challenges:

1. **Skill Variations:** Same skill written differently (js, JavaScript, ES6)
   - **Solution:** Built comprehensive skills database with 1400+ skills and variations

2. **Importance Weighting:** Not all skills are equally important
   - **Solution:** Context analysis to detect "required" vs "preferred" skills

3. **Performance:** Processing multiple resumes takes time
   - **Solution:** Background threading + progress tracking for better UX

4. **File Format Handling:** Different formats (PDF, DOCX, TXT)
   - **Solution:** Separate extractors for each format, unified text processing

5. **Synonym Matching:** "Machine Learning" vs "ML"
   - **Solution:** Synonym manager with bidirectional lookup

**Q17: How do you validate the accuracy of your scoring?**

**A:** Several validation approaches:

1. **Test Data:** Created sample resumes with known skill sets
2. **Manual Review:** Compared system rankings with human expert rankings
3. **Component Testing:** Tested each scoring component separately
4. **Edge Cases:** Tested with missing skills, partial matches, etc.
5. **Explanation Generation:** Detailed breakdowns help verify correctness

The weighted scoring approach (40% keywords, 40% skills, 20% TF-IDF) was tuned based on testing to give balanced results.

**Q18: How do you handle errors and edge cases?**

**A:** Comprehensive error handling:

1. **File Validation:** Check format, size, content before processing
2. **Graceful Degradation:** If proficiency detection fails, use defaults
3. **Try-Catch Blocks:** Wrap critical operations with error handling
4. **Logging:** Detailed logs for debugging
5. **User Feedback:** Clear error messages in API responses
6. **Session Cleanup:** Auto-delete failed sessions

Example: If a PDF is corrupted, we log the error, skip that resume, and continue processing others.

**Q19: What security measures did you implement?**

**A:** Security considerations:

1. **File Validation:** Only allow .txt, .pdf, .docx formats
2. **File Size Limits:** Max 10MB per file to prevent DoS
3. **Secure Filenames:** Use `secure_filename()` to prevent path traversal
4. **CORS Configuration:** Restrict origins in production
5. **Session Expiration:** Auto-delete after 1 hour
6. **Input Sanitization:** Validate all user inputs
7. **No Code Execution:** Only extract text, never execute file content
8. **HTTPS:** SSL/TLS in production (Nginx)

**Q20: How would you improve this system?**

**A:** Potential improvements:

1. **Machine Learning Model:** Train custom model on labeled resume data
2. **Database Integration:** PostgreSQL for persistent storage
3. **User Accounts:** Save screening history, preferences
4. **Advanced Analytics:** Skill gap analysis, market trends
5. **Resume Parsing:** Extract structured data (education, work history)
6. **Batch Processing:** Handle 100+ resumes efficiently
7. **API Rate Limiting:** Prevent abuse
8. **Caching:** Cache job description analysis for repeated use
9. **Multi-Language Support:** Support non-English resumes
10. **Integration:** Connect with ATS systems, LinkedIn


### Frontend Questions

**Q21: Why did you choose React for the frontend?**

**A:** React was chosen for several reasons:

1. **Component-Based:** Reusable UI components (FileDropZone, CandidateCard)
2. **Virtual DOM:** Efficient updates for real-time progress tracking
3. **Large Ecosystem:** Many libraries available (React Dropzone, Framer Motion)
4. **TypeScript Support:** Excellent type safety and developer experience
5. **Industry Standard:** Widely used, good for learning and career

**Q22: How does the file upload work?**

**A:** File upload process:

1. **User Action:** Drag-and-drop or click to select files
2. **Client Validation:** Check format, size, count (minimum 3 resumes)
3. **FormData Creation:** Package files for multipart/form-data
4. **API Call:** POST to `/api/upload` with Axios
5. **Progress Tracking:** Monitor upload progress
6. **Session ID:** Receive session ID from server
7. **Start Screening:** Automatically call `/api/screen`

We use React Dropzone library for the drag-and-drop functionality.

**Q23: How do you track processing progress?**

**A:** Progress tracking implementation:

1. **Polling:** Frontend polls `/api/status/:sessionId` every 1 second
2. **Progress Updates:** Backend updates progress (0-100%) at each step
3. **Current Step:** Shows what's happening ("Processing resumes...")
4. **Resume Counter:** Shows "Processing 5/10 resumes"
5. **Progress Bar:** Visual indicator with smooth animations
6. **Completion:** Stop polling when status is 'completed' or 'error'

This gives users real-time feedback on long-running operations.

**Q24: What is Tailwind CSS and why use it?**

**A:** Tailwind CSS is a utility-first CSS framework. Benefits:

1. **Rapid Development:** Build UIs quickly with utility classes
2. **Consistency:** Predefined spacing, colors, typography
3. **Responsive:** Built-in responsive design utilities
4. **Small Bundle:** Only includes used classes (tree-shaking)
5. **Customizable:** Easy to customize design system
6. **No CSS Files:** Styles in JSX, easier to maintain

Example: `className="bg-blue-500 text-white px-4 py-2 rounded-lg"`

**Q25: How do you handle animations?**

**A:** We use Framer Motion for animations:

1. **Page Transitions:** Smooth transitions between upload and results views
2. **Card Animations:** Stagger animations for candidate cards
3. **Progress Bar:** Smooth progress updates
4. **Hover Effects:** Interactive button and card hover states
5. **Loading States:** Skeleton screens and spinners

Animations improve user experience and make the app feel more polished.


### Deployment Questions

**Q26: What is Docker and why use it?**

**A:** Docker is a containerization platform. Benefits:

1. **Consistency:** Same environment in dev, test, and production
2. **Isolation:** Each container is isolated from others
3. **Portability:** Run anywhere Docker is installed
4. **Easy Deployment:** Single command to deploy entire stack
5. **Resource Efficiency:** Lighter than virtual machines
6. **Version Control:** Dockerfile tracks infrastructure as code

Our Dockerfile uses multi-stage builds to optimize image size.

**Q27: Explain your Docker setup.**

**A:** We use Docker Compose with two services:

1. **App Container:**
   - Python 3.11 with Flask + Gunicorn
   - Includes spaCy model and dependencies
   - Serves API on port 8000
   - Health checks every 30 seconds

2. **Nginx Container:**
   - Serves static frontend files
   - Reverse proxy to Flask API
   - SSL/TLS termination
   - Gzip compression
   - Listens on ports 80 and 443

**Volumes:**
- `uploads`: Persistent storage for uploaded files

**Q28: What is Gunicorn and why use it?**

**A:** Gunicorn is a production WSGI server for Python. Benefits:

1. **Production-Ready:** Designed for production use
2. **Multiple Workers:** Handles concurrent requests
3. **Process Management:** Automatic worker restart on failure
4. **Performance:** Much faster than Flask's dev server
5. **Configurable:** Worker count, timeout, logging

Configuration: 4 workers, 30-second timeout, access logging

**Q29: How do you monitor the application in production?**

**A:** Monitoring strategy:

1. **Health Checks:** `/health` endpoint for uptime monitoring
2. **Docker Health Checks:** Container-level health monitoring
3. **Logging:** Structured logs to stdout/stderr
4. **Metrics:** CPU, memory, disk usage
5. **Error Tracking:** Log errors with stack traces
6. **Performance:** Track request duration, throughput

In production, we'd add tools like Prometheus, Grafana, or Datadog.

**Q30: What would you do differently for a production system?**

**A:** Production enhancements:

1. **Database:** PostgreSQL for persistent storage
2. **Caching:** Redis for session storage and caching
3. **Message Queue:** Celery + RabbitMQ for distributed processing
4. **CDN:** CloudFront or Cloudflare for static assets
5. **Monitoring:** Prometheus + Grafana for metrics
6. **Logging:** ELK stack for log aggregation
7. **CI/CD:** GitHub Actions for automated testing and deployment
8. **Load Balancer:** Multiple app instances behind load balancer
9. **Auto-Scaling:** Scale based on load
10. **Backup:** Automated backups of data and configurations


---

## Key Concepts to Remember

### 1. NLP (Natural Language Processing)
- **Definition:** Branch of AI that helps computers understand human language
- **Our Use:** Extract skills, keywords, entities from resumes and job descriptions
- **Library:** spaCy (industrial-strength NLP)

### 2. Machine Learning
- **Definition:** Algorithms that learn patterns from data
- **Our Use:** TF-IDF for content similarity, potential for custom models
- **Library:** scikit-learn

### 3. REST API
- **Definition:** Architectural style for web services using HTTP
- **Our Use:** 6 endpoints for upload, screening, status, results, export, health
- **Framework:** Flask

### 4. Session Management
- **Definition:** Tracking user state across multiple requests
- **Our Use:** Track screening progress, store results temporarily
- **Implementation:** In-memory dictionary with UUID keys

### 5. Background Processing
- **Definition:** Running tasks asynchronously without blocking
- **Our Use:** Process resumes in background thread while API responds immediately
- **Implementation:** Python threading module

### 6. Containerization
- **Definition:** Packaging application with dependencies in isolated containers
- **Our Use:** Docker for consistent deployment across environments
- **Tools:** Docker, Docker Compose

### 7. Weighted Scoring
- **Definition:** Combining multiple scores with different importance levels
- **Our Use:** 40% keywords + 40% skills + 20% TF-IDF
- **Benefit:** Balanced evaluation considering multiple factors

### 8. Skill Normalization
- **Definition:** Converting variations to standard forms
- **Our Use:** "js" → "JavaScript", "py" → "Python"
- **Benefit:** Better matching, fewer false negatives

### 9. Importance Weighting
- **Definition:** Assigning different weights to different skills
- **Our Use:** Critical skills (0.8-1.0), preferred skills (0.3-0.6)
- **Benefit:** Prioritizes must-have skills over nice-to-have

### 10. Proficiency Detection
- **Definition:** Determining skill level from context
- **Our Use:** Beginner, intermediate, expert based on keywords and years
- **Benefit:** Rewards deeper expertise with score bonuses

---

## Project Statistics

### Code Metrics
- **Total Lines of Code:** ~5,000+ lines
- **Backend Files:** 15+ Python modules
- **Frontend Files:** 20+ TypeScript/React components
- **API Endpoints:** 6 REST endpoints
- **Skills Database:** 1,400+ skills with variations
- **Test Files:** 10+ test modules

### Features
- **File Formats Supported:** 3 (TXT, PDF, DOCX)
- **Minimum Resumes:** 3 per screening
- **Maximum File Size:** 10MB per file
- **Session Timeout:** 1 hour
- **Scoring Components:** 3 (keywords, skills, TF-IDF)
- **Confidence Levels:** 3 (low, medium, high)
- **Proficiency Levels:** 3 (beginner, intermediate, expert)

### Performance
- **Average Processing Time:** 10-30 seconds for 5 resumes
- **Concurrent Users:** Supports multiple simultaneous screenings
- **Memory Usage:** ~500MB per screening session
- **API Response Time:** <100ms for status checks


---

## Presentation Tips

### Opening (2 minutes)
1. **Problem Statement:** Manual resume screening is time-consuming and subjective
2. **Solution:** AI-powered automated screening using NLP and ML
3. **Demo:** Show the web interface briefly

### Technical Overview (5 minutes)
1. **Architecture:** Three-tier architecture diagram
2. **Technology Stack:** Python, Flask, spaCy, React, Docker
3. **Key Components:** Document loader, NLP processor, scoring engine, ranking engine
4. **Algorithms:** TF-IDF, cosine similarity, weighted scoring

### Live Demo (5 minutes)
1. **Upload Files:** Show drag-and-drop interface
2. **Processing:** Show real-time progress tracking
3. **Results:** Show ranked candidates with scores
4. **Explanation:** Show detailed breakdown for top candidate
5. **Export:** Download CSV results

### Technical Deep Dive (5 minutes)
1. **Skill Extraction:** How we find and normalize skills
2. **Importance Weighting:** Critical vs preferred skills
3. **Proficiency Detection:** Expert vs beginner detection
4. **Scoring Formula:** Explain the weighted scoring

### Challenges & Solutions (2 minutes)
1. **Challenge:** Skill variations (js, JavaScript, ES6)
   - **Solution:** Comprehensive skills database with 1400+ skills
2. **Challenge:** Importance weighting
   - **Solution:** Context analysis for "required" vs "preferred"
3. **Challenge:** Performance
   - **Solution:** Background threading + progress tracking

### Future Enhancements (1 minute)
1. Custom ML model trained on labeled data
2. Database integration for persistence
3. Advanced analytics and insights
4. Integration with ATS systems

### Q&A Preparation
- Be ready to explain any component in detail
- Have code examples ready to show
- Know the algorithms and formulas
- Understand trade-offs in design decisions

---

## Quick Reference Commands

### Development
```bash
# Backend
python run_api.py

# Frontend
cd frontend && npm run dev

# Tests
pytest tests/
cd frontend && npm run test
```

### Docker
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Stop
docker-compose down

# Rebuild
docker-compose build --no-cache
```

### Useful Paths
- Backend API: `http://localhost:5000`
- Frontend: `http://localhost:3000`
- Health Check: `http://localhost:5000/health`
- API Docs: See `api/routes.py`

---

## Final Checklist for Viva

### Must Know
- [ ] Project purpose and problem it solves
- [ ] System architecture (three-tier)
- [ ] Technology stack and why each was chosen
- [ ] How scoring algorithm works (formula)
- [ ] What is TF-IDF and how it's used
- [ ] How skill extraction and normalization works
- [ ] Importance weighting and proficiency detection
- [ ] API endpoints and their purposes
- [ ] How background processing works
- [ ] Docker deployment setup

### Should Know
- [ ] spaCy and NLP concepts
- [ ] Cosine similarity calculation
- [ ] Session management implementation
- [ ] Error handling strategies
- [ ] Security measures implemented
- [ ] Testing approach
- [ ] Performance considerations
- [ ] Scalability design decisions

### Good to Know
- [ ] Specific code implementations
- [ ] Alternative approaches considered
- [ ] Future enhancement ideas
- [ ] Industry best practices followed
- [ ] Comparison with existing solutions

---

## Conclusion

This Resume Screening AI project demonstrates:
- **Full-stack development** skills (Python backend + React frontend)
- **NLP and ML** knowledge (spaCy, TF-IDF, cosine similarity)
- **Software engineering** practices (modular design, error handling, testing)
- **DevOps** skills (Docker, containerization, deployment)
- **Problem-solving** ability (handling skill variations, importance weighting)

The system successfully automates resume screening, saving time for HR teams while providing objective, explainable rankings. It's production-ready with proper error handling, security measures, and deployment configuration.

**Key Takeaway:** This project combines AI/ML with practical software engineering to solve a real-world business problem.

---

**Good luck with your viva and presentation! 🎓**
