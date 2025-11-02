# Web UI Design Document

## Overview

The Web UI for the Resume Screening AI system will be a modern, single-page application (SPA) that provides an intuitive interface for uploading files, monitoring processing progress, and viewing ranked results. The application will consist of a React-based frontend communicating with a Flask REST API backend that wraps the existing Python resume screening system.

The design emphasizes visual appeal with smooth animations, professional textures, and responsive layouts to create an engaging user experience. The architecture separates concerns between the presentation layer (React), API layer (Flask), and business logic layer (existing Python modules).

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Web Browser                             │
│  ┌───────────────────────────────────────────────────────┐  │
│  │           React Frontend (SPA)                        │  │
│  │  - File Upload Components                             │  │
│  │  - Progress Tracking                                  │  │
│  │  - Results Dashboard                                  │  │
│  │  - Animations & Styling                               │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ HTTP/REST API
                            │ (JSON)
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                    Flask API Server                          │
│  ┌───────────────────────────────────────────────────────┐  │
│  │              REST API Endpoints                       │  │
│  │  - POST /api/upload                                   │  │
│  │  - POST /api/screen                                   │  │
│  │  - GET  /api/status/:sessionId                        │  │
│  │  - GET  /api/results/:sessionId                       │  │
│  └───────────────────────────────────────────────────────┘  │
│  ┌───────────────────────────────────────────────────────┐  │
│  │           Session Management                          │  │
│  │  - File Storage                                       │  │
│  │  - Progress Tracking                                  │  │
│  │  - Result Caching                                     │  │
│  └───────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                            │
                            │ Direct Function Calls
                            ▼
┌─────────────────────────────────────────────────────────────┐
│          Existing Resume Screening System                    │
│  - DocumentLoader                                            │
│  - NLPProcessor                                              │
│  - ScoringEngine                                             │
│  - RankingEngine                                             │
└─────────────────────────────────────────────────────────────┘
```

### Technology Stack

**Frontend:**
- React 18+ (UI framework)
- TypeScript (type safety)
- Tailwind CSS (utility-first styling)
- Framer Motion (animations)
- Axios (HTTP client)
- React Dropzone (file upload)

**Backend:**
- Flask 3.0+ (web framework)
- Flask-CORS (cross-origin support)
- Werkzeug (file handling)
- Python 3.8+ (runtime)

**Existing System:**
- All current Python modules remain unchanged

## Components and Interfaces

### Frontend Components

#### 1. App Component (Root)
**Responsibility:** Application shell and routing between views

**State:**
- `currentView`: 'upload' | 'processing' | 'results'
- `sessionId`: string | null

**Methods:**
- `handleStartScreening()`: Transitions to processing view
- `handleNewScreening()`: Resets state and returns to upload view

#### 2. UploadView Component
**Responsibility:** File upload interface with drag-and-drop support

**State:**
- `jobDescriptionFile`: File | null
- `resumeFiles`: File[]
- `uploadErrors`: string[]
- `isValid`: boolean

**Methods:**
- `handleJobDescriptionUpload(file: File)`: Validates and stores job description
- `handleResumeUpload(files: File[])`: Validates and stores resume files
- `removeResumeFile(index: number)`: Removes a resume from the list
- `validateFiles()`: Checks file types, sizes, and minimum requirements
- `handleSubmit()`: Initiates screening process

**Sub-components:**
- `FileDropZone`: Drag-and-drop area with hover animations
- `FileList`: Displays uploaded files with remove buttons
- `ValidationMessage`: Shows errors and requirements

#### 3. ProcessingView Component
**Responsibility:** Displays real-time progress during screening

**State:**
- `sessionId`: string
- `progress`: number (0-100)
- `currentStep`: string
- `currentResume`: string
- `processedCount`: number
- `totalCount`: number
- `error`: string | null

**Methods:**
- `pollProgress()`: Fetches progress updates every 1 second
- `handleError(error: string)`: Displays error and provides retry option

**Sub-components:**
- `ProgressBar`: Animated progress indicator
- `ProcessingSteps`: Visual step indicator
- `CurrentActivity`: Shows what's being processed

#### 4. ResultsView Component
**Responsibility:** Displays ranked candidates and detailed information

**State:**
- `candidates`: RankedCandidate[]
- `selectedCandidate`: RankedCandidate | null
- `showAllCandidates`: boolean
- `sortBy`: 'rank' | 'score' | 'name'

**Methods:**
- `handleCandidateClick(candidate: RankedCandidate)`: Opens detail view
- `handleExportCSV()`: Downloads results as CSV
- `toggleShowAll()`: Expands/collapses candidate list

**Sub-components:**
- `CandidateCard`: Individual candidate summary card
- `CandidateDetail`: Expanded view with full information
- `ScoreBreakdown`: Visual representation of score components
- `SkillsComparison`: Matched vs missing skills visualization

#### 5. Animation Components

**LoadingSpinner:**
- Rotating gradient circle with pulse effect
- Used during API calls

**FileUploadAnimation:**
- Fade-in and slide-up for uploaded files
- Staggered timing for multiple files

**ProgressAnimation:**
- Smooth progress bar fill with easing
- Pulsing indicator for active processing

**CardEntranceAnimation:**
- Staggered fade-in and slide-up for candidate cards
- 100ms delay between each card

### Backend API Endpoints

#### POST /api/upload
**Purpose:** Upload and validate files for a screening session

**Request:**
- Content-Type: multipart/form-data
- Fields:
  - `jobDescription`: File (required)
  - `resumes`: File[] (minimum 3, required)

**Response:**
```json
{
  "sessionId": "uuid-string",
  "jobDescriptionName": "job.txt",
  "resumeCount": 5,
  "resumeNames": ["resume1.pdf", "resume2.pdf", ...]
}
```

**Validation:**
- File extensions: .txt, .pdf, .docx only
- File size: Maximum 10MB per file
- Minimum 3 resume files
- Job description minimum 10 words

**Error Response:**
```json
{
  "error": "Validation failed",
  "details": ["At least 3 resume files required", ...]
}
```

#### POST /api/screen
**Purpose:** Start the screening process for a session

**Request:**
```json
{
  "sessionId": "uuid-string"
}
```

**Response:**
```json
{
  "sessionId": "uuid-string",
  "status": "processing",
  "message": "Screening started"
}
```

**Process:**
1. Validates session exists
2. Spawns background thread for processing
3. Returns immediately
4. Updates progress in session storage

#### GET /api/status/:sessionId
**Purpose:** Get current processing status and progress

**Response:**
```json
{
  "sessionId": "uuid-string",
  "status": "processing" | "completed" | "error",
  "progress": 65,
  "currentStep": "Processing resumes with NLP",
  "currentResume": "John_Doe_Resume.pdf",
  "processedCount": 3,
  "totalCount": 5,
  "error": null
}
```

**Polling:** Frontend polls this endpoint every 1 second during processing

#### GET /api/results/:sessionId
**Purpose:** Retrieve screening results for a completed session

**Response:**
```json
{
  "sessionId": "uuid-string",
  "candidates": [
    {
      "rank": 1,
      "candidateName": "John Doe",
      "totalScore": 87.5,
      "confidence": "high",
      "keywordScore": 85.0,
      "skillScore": 90.0,
      "tfidfScore": 88.0,
      "matchedKeywords": ["python", "machine learning", ...],
      "matchedSkills": ["python", "tensorflow", ...],
      "missingSkills": ["kubernetes"],
      "experienceYears": 5,
      "explanation": "Rank #1 - John Doe\nOverall Score: 87.5/100..."
    },
    ...
  ]
}
```

#### GET /api/export/:sessionId
**Purpose:** Download results as CSV file

**Response:**
- Content-Type: text/csv
- Content-Disposition: attachment; filename="resume_screening_results_YYYYMMDD_HHMMSS.csv"

**CSV Format:**
```
Rank,Candidate Name,Total Score,Keyword Score,Skill Score,TF-IDF Score,Confidence,Matched Skills,Missing Skills,Experience Years
1,John Doe,87.5,85.0,90.0,88.0,high,"python,tensorflow","kubernetes",5
```

### Backend Session Management

**Session Storage Structure:**
```python
{
  "session_id": {
    "files": {
      "job_description": "path/to/job.txt",
      "resumes": ["path/to/resume1.pdf", ...]
    },
    "status": "processing",
    "progress": 65,
    "current_step": "Processing resumes with NLP",
    "current_resume": "John_Doe_Resume.pdf",
    "processed_count": 3,
    "total_count": 5,
    "results": None,  # Populated when complete
    "error": None,
    "created_at": "2025-10-31T10:30:00Z",
    "updated_at": "2025-10-31T10:31:05Z"
  }
}
```

**Session Lifecycle:**
1. Created on file upload
2. Updated during processing
3. Completed with results
4. Cleaned up after 1 hour of inactivity

## Data Models

### Frontend TypeScript Interfaces

```typescript
interface UploadedFile {
  file: File;
  name: string;
  size: number;
  type: string;
}

interface ScreeningSession {
  sessionId: string;
  status: 'uploading' | 'processing' | 'completed' | 'error';
  progress: number;
  currentStep: string;
  error?: string;
}

interface RankedCandidate {
  rank: number;
  candidateName: string;
  totalScore: number;
  confidence: 'low' | 'medium' | 'high';
  keywordScore: number;
  skillScore: number;
  tfidfScore: number;
  matchedKeywords: string[];
  matchedSkills: string[];
  missingSkills: string[];
  experienceYears: number | null;
  explanation: string;
}

interface ScreeningResults {
  sessionId: string;
  candidates: RankedCandidate[];
  timestamp: string;
}
```

### Backend Data Transformation

The Flask API will transform existing Python data models to JSON:

```python
def serialize_ranked_candidate(candidate: RankedCandidate) -> dict:
    """Convert RankedCandidate to JSON-serializable dict"""
    return {
        "rank": candidate.rank,
        "candidateName": candidate.resume.document.candidate_name,
        "totalScore": round(candidate.score.total_score, 1),
        "confidence": candidate.confidence,
        "keywordScore": round(candidate.score.keyword_match_score, 1),
        "skillScore": round(candidate.score.skill_match_score, 1),
        "tfidfScore": round(candidate.score.tfidf_similarity_score, 1),
        "matchedKeywords": candidate.score.matched_keywords,
        "matchedSkills": candidate.score.matched_skills,
        "missingSkills": candidate.score.missing_skills,
        "experienceYears": candidate.resume.experience_years,
        "explanation": candidate.explanation
    }
```

## Error Handling

### Frontend Error Handling

**File Upload Errors:**
- Invalid file type: "Only .txt, .pdf, and .docx files are supported"
- File too large: "File size must be under 10MB"
- Too few resumes: "Please upload at least 3 resume files"
- Upload failed: "Failed to upload files. Please try again."

**Processing Errors:**
- API unreachable: "Cannot connect to server. Please check your connection."
- Processing failed: Display error message from backend with retry option
- Timeout: "Processing is taking longer than expected. Please try again."

**Display Strategy:**
- Non-critical errors: Toast notification, auto-dismiss after 5 seconds
- Critical errors: Modal dialog with retry/cancel options
- Validation errors: Inline messages near relevant form fields

### Backend Error Handling

**File Validation Errors:**
```python
@app.errorhandler(ValidationError)
def handle_validation_error(error):
    return jsonify({
        "error": "Validation failed",
        "details": error.messages
    }), 400
```

**Processing Errors:**
```python
try:
    # Run screening pipeline
    pipeline.process_resumes(...)
except Exception as e:
    session["status"] = "error"
    session["error"] = str(e)
    logger.error(f"Screening failed: {e}", exc_info=True)
```

**Error Response Format:**
```json
{
  "error": "Error type",
  "message": "Human-readable message",
  "details": ["Additional info"],
  "timestamp": "2025-10-31T10:30:00Z"
}
```

## Testing Strategy

### Frontend Testing

**Unit Tests (Jest + React Testing Library):**
- Component rendering and props
- State management and updates
- Event handlers and user interactions
- File validation logic
- Data transformation functions

**Integration Tests:**
- File upload flow
- API communication
- Progress polling
- Results display
- CSV export

**E2E Tests (Cypress):**
- Complete screening workflow
- Error scenarios
- Responsive behavior
- Animation performance

**Test Coverage Goals:**
- Components: 80%
- Utilities: 90%
- API client: 85%

### Backend Testing

**Unit Tests (pytest):**
- API endpoint handlers
- Request validation
- Response serialization
- Session management
- File handling

**Integration Tests:**
- Full screening pipeline through API
- File upload and storage
- Progress tracking
- Result retrieval
- CSV generation

**Test Coverage Goals:**
- API routes: 90%
- Session management: 85%
- Serialization: 90%

### Performance Testing

**Load Testing:**
- Concurrent sessions: Test 10 simultaneous screening sessions
- Large files: Test with maximum file sizes (10MB)
- Many resumes: Test with 20+ resume files

**Performance Targets:**
- API response time: < 200ms (excluding processing)
- File upload: < 5 seconds for 10MB
- Progress updates: < 100ms latency
- Results display: < 1 second to render

## Visual Design Specifications

### Color Palette

**Primary Colors:**
- Primary Blue: #3B82F6
- Primary Dark: #1E40AF
- Primary Light: #DBEAFE

**Semantic Colors:**
- Success Green: #10B981
- Warning Yellow: #F59E0B
- Error Red: #EF4444
- Info Blue: #06B6D4

**Neutral Colors:**
- Background: #F9FAFB
- Surface: #FFFFFF
- Border: #E5E7EB
- Text Primary: #111827
- Text Secondary: #6B7280

**Confidence Level Colors:**
- High: #10B981 (Green)
- Medium: #F59E0B (Yellow)
- Low: #EF4444 (Red)

### Typography

**Font Family:**
- Primary: 'Inter', system-ui, sans-serif
- Monospace: 'Fira Code', monospace (for scores)

**Font Sizes:**
- Heading 1: 2.5rem (40px)
- Heading 2: 2rem (32px)
- Heading 3: 1.5rem (24px)
- Body: 1rem (16px)
- Small: 0.875rem (14px)
- Tiny: 0.75rem (12px)

### Spacing System

Based on 4px base unit:
- xs: 4px
- sm: 8px
- md: 16px
- lg: 24px
- xl: 32px
- 2xl: 48px
- 3xl: 64px

### Animation Specifications

**Timing Functions:**
- Ease Out: cubic-bezier(0.0, 0.0, 0.2, 1) - For entrances
- Ease In: cubic-bezier(0.4, 0.0, 1, 1) - For exits
- Ease In Out: cubic-bezier(0.4, 0.0, 0.2, 1) - For transitions

**Duration Standards:**
- Fast: 150ms - Hover effects, small changes
- Normal: 300ms - Component transitions
- Slow: 500ms - Page transitions, complex animations

**Specific Animations:**

1. **File Upload Animation:**
   - Fade in: opacity 0 → 1
   - Slide up: translateY(20px) → 0
   - Duration: 300ms
   - Easing: ease-out
   - Stagger: 50ms between items

2. **Progress Bar:**
   - Width transition: 300ms ease-out
   - Pulse effect: scale(1) → scale(1.05) → scale(1), 1s infinite

3. **Candidate Card Entrance:**
   - Fade in: opacity 0 → 1
   - Slide up: translateY(30px) → 0
   - Duration: 400ms
   - Easing: ease-out
   - Stagger: 100ms between cards

4. **Button Hover:**
   - Scale: 1 → 1.02
   - Shadow: elevation increase
   - Duration: 150ms
   - Easing: ease-out

5. **Error Shake:**
   - TranslateX: 0 → -10px → 10px → 0
   - Duration: 500ms
   - Easing: ease-in-out

### Texture and Visual Effects

**Shadows:**
- Small: 0 1px 2px rgba(0, 0, 0, 0.05)
- Medium: 0 4px 6px rgba(0, 0, 0, 0.1)
- Large: 0 10px 15px rgba(0, 0, 0, 0.1)
- XL: 0 20px 25px rgba(0, 0, 0, 0.15)

**Gradients:**
- Primary: linear-gradient(135deg, #3B82F6 0%, #1E40AF 100%)
- Success: linear-gradient(135deg, #10B981 0%, #059669 100%)
- Background: linear-gradient(180deg, #F9FAFB 0%, #FFFFFF 100%)

**Border Radius:**
- Small: 4px
- Medium: 8px
- Large: 12px
- XL: 16px
- Full: 9999px (pills/circles)

**Backdrop Effects:**
- Blur: backdrop-filter: blur(8px)
- Opacity: rgba(255, 255, 255, 0.8)

## Responsive Design

### Breakpoints

- Mobile: < 640px
- Tablet: 640px - 1024px
- Desktop: > 1024px

### Layout Adaptations

**Mobile (< 640px):**
- Single column layout
- Full-width cards
- Stacked file upload zones
- Simplified navigation
- Touch-optimized buttons (44x44px minimum)

**Tablet (640px - 1024px):**
- Two-column grid for candidate cards
- Side-by-side file upload zones
- Expanded detail views as overlays

**Desktop (> 1024px):**
- Three-column grid for candidate cards
- Side-by-side layout for upload zones
- Inline detail views with smooth expansion
- Hover effects enabled

## Security Considerations

**File Upload Security:**
- Validate file extensions on both client and server
- Scan file content type (magic bytes), not just extension
- Limit file sizes to prevent DoS
- Store uploaded files in isolated directory
- Generate unique filenames to prevent overwrites
- Clean up files after processing

**API Security:**
- CORS configuration for allowed origins
- Rate limiting on endpoints
- Session ID validation
- Input sanitization
- Error messages don't expose system details

**Data Privacy:**
- No persistent storage of resume content
- Session cleanup after 1 hour
- No logging of PII
- Secure file deletion after processing

## Deployment Considerations

**Frontend Build:**
- Production build with minification
- Code splitting for optimal loading
- Asset optimization (images, fonts)
- Service worker for offline capability (optional)

**Backend Deployment:**
- WSGI server (Gunicorn) for production
- Environment-based configuration
- Logging configuration
- Health check endpoint

**Infrastructure:**
- Reverse proxy (Nginx) for static files
- SSL/TLS certificates
- File storage with cleanup cron job
- Monitoring and alerting

## Future Enhancements

**Phase 2 Features:**
- User authentication and saved sessions
- Batch processing of multiple job descriptions
- Custom scoring weight configuration
- Resume parsing improvements
- Candidate comparison tool
- Email notifications when processing completes
- Dark mode theme
- Internationalization (i18n)
