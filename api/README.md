# Resume Screening API

Flask-based REST API for the Resume Screening Web UI.

## Structure

```
api/
├── __init__.py          # Package initialization
├── app.py               # Flask application factory
├── config.py            # Configuration settings
├── routes.py            # API endpoint definitions (blueprints)
├── session_manager.py   # Session management and file storage
└── README.md            # This file
```

## Features

- **Flask Application**: Web framework with CORS support
- **Blueprint Architecture**: Modular route organization
- **Session Management**: In-memory session storage with automatic cleanup
- **File Upload Handling**: Werkzeug-based file validation and storage
- **Logging**: Configurable logging with different levels per environment

## Configuration

Configuration is managed through `config.py` with environment-specific settings:

- **Development**: Debug mode enabled, verbose logging
- **Production**: Debug disabled, restricted CORS, warning-level logging
- **Testing**: Test mode with isolated upload directory

### Key Settings

- `MAX_CONTENT_LENGTH`: 10MB maximum file size
- `ALLOWED_EXTENSIONS`: .txt, .pdf, .docx
- `MIN_RESUME_COUNT`: 3 minimum resumes required
- `SESSION_MAX_AGE`: 1 hour session lifetime

## API Endpoints

All endpoints are prefixed with `/api`:

- `POST /api/upload` - Upload job description and resume files
- `POST /api/screen` - Start screening process for a session
- `GET /api/status/:sessionId` - Get current processing status
- `GET /api/results/:sessionId` - Retrieve screening results
- `GET /api/export/:sessionId` - Export results as CSV

Additional endpoints:
- `GET /health` - Health check endpoint

### Response Format

#### GET /api/results/:sessionId

Returns screening results with ranked candidates. The response includes enhanced skill analysis data:

```json
{
  "sessionId": "uuid-string",
  "candidates": [
    {
      "rank": 1,
      "candidateName": "John Doe",
      "totalScore": 85.5,
      "confidence": "high",
      "keywordScore": 80.0,
      "skillScore": 90.0,
      "tfidfScore": 86.0,
      "matchedKeywords": ["python", "django"],
      "matchedSkills": ["python", "javascript"],
      "missingSkills": ["kubernetes", "docker"],
      "experienceYears": 5,
      "explanation": "Strong candidate with relevant experience",
      
      // Enhanced fields (optional, included when advanced skill analysis is enabled)
      "skillMatches": [
        {
          "jobSkill": "Python",
          "resumeSkill": "Python",
          "isSynonymMatch": false,
          "baseScore": 1.0,
          "importanceWeight": 0.8,
          "proficiencyLevel": "expert",
          "proficiencyBonus": 0.2,
          "finalScore": 0.96
        },
        {
          "jobSkill": "JavaScript",
          "resumeSkill": "JS",
          "isSynonymMatch": true,
          "baseScore": 1.0,
          "importanceWeight": 0.6,
          "proficiencyLevel": "intermediate",
          "proficiencyBonus": 0.0,
          "finalScore": 0.6
        }
      ],
      "missingCriticalSkills": ["AWS", "Docker"]
    }
  ]
}
```

**Enhanced Fields:**

- `skillMatches` (optional): Detailed breakdown of each skill match including:
  - `jobSkill`: The skill term from the job description
  - `resumeSkill`: The matching skill term found in the resume
  - `isSynonymMatch`: Whether the match was made through synonym detection
  - `baseScore`: Base match score before applying weights (0.0-1.0)
  - `importanceWeight`: Importance weight of the skill (0.0-1.0)
  - `proficiencyLevel`: Detected proficiency level (beginner, intermediate, expert)
  - `proficiencyBonus`: Bonus multiplier for proficiency (0.0-0.2)
  - `finalScore`: Final weighted score after all factors

- `missingCriticalSkills` (optional): List of missing skills with importance weight > 0.7

**Backward Compatibility:**

The enhanced fields (`skillMatches` and `missingCriticalSkills`) are optional and only included when the advanced skill analysis features are enabled. Existing API clients will continue to work without modification.

## Session Management

The `SessionManager` class handles:

- **Session Creation**: Unique UUID-based session IDs
- **File Storage**: Session-specific directories in uploads folder
- **Progress Tracking**: Real-time status and progress updates
- **Automatic Cleanup**: Background thread removes sessions older than 1 hour
- **Thread Safety**: Lock-based synchronization for concurrent access

### Session Data Structure

```python
{
    'session_id': 'uuid-string',
    'status': 'created' | 'processing' | 'completed' | 'error',
    'files': {
        'job_description': 'path/to/file',
        'resumes': ['path1', 'path2', ...]
    },
    'progress': 0-100,
    'current_step': 'Processing step description',
    'current_resume': 'filename.pdf',
    'processed_count': 3,
    'total_count': 5,
    'results': None,  # Populated when complete
    'error': None,
    'created_at': 'ISO timestamp',
    'updated_at': 'ISO timestamp'
}
```

## Running the API

### Development

```bash
python run_api.py
```

The API will start on `http://localhost:5000`

### Production

Use a WSGI server like Gunicorn:

```bash
gunicorn -w 4 -b 0.0.0.0:5000 "api.app:create_app()"
```

### Environment Variables

- `FLASK_ENV`: Environment name (development/production/testing)
- `SECRET_KEY`: Flask secret key for sessions
- `CORS_ORIGINS`: Comma-separated list of allowed origins
- `LOG_LEVEL`: Logging level (DEBUG/INFO/WARNING/ERROR)

## Testing

Run the setup verification script:

```bash
python test_api_setup.py
```

This verifies:
- Flask app creation
- Configuration loading
- Blueprint registration
- Route registration
- Session manager functionality

## Next Steps

The current implementation provides the foundation. Subsequent tasks will implement:

1. File upload validation and storage (Task 2)
2. Screening process integration (Task 3)
3. Results retrieval and export (Task 4)
