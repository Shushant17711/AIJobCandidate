# Quick Viva Guide - Resume Screening AI

## 30-Second Elevator Pitch
"I built an AI-powered resume screening system that automatically analyzes and ranks job candidates. It uses Natural Language Processing with spaCy to extract skills and experience from resumes, then scores them against job descriptions using a weighted algorithm combining keyword matching, skill matching, and TF-IDF similarity. The system has a React frontend and Flask backend, deployed with Docker."

## Top 10 Must-Know Points

### 1. **What It Does**
Automatically screens resumes against job descriptions and ranks candidates by relevance score (0-100).

### 2. **Core Technologies**
- **Backend:** Python, Flask, spaCy (NLP), scikit-learn (ML)
- **Frontend:** React, TypeScript, Tailwind CSS
- **Deployment:** Docker, Gunicorn, Nginx

### 3. **Scoring Formula**
```
Total Score = (Keyword Match × 40%) + (Skill Match × 40%) + (TF-IDF × 20%) + Bonus
```

### 4. **TF-IDF Explained**
Statistical measure of word importance. Converts text to vectors, calculates cosine similarity. Measures overall content similarity between resume and job description.

### 5. **Skill Extraction**
- Database of 1400+ skills with variations
- Regex pattern matching with word boundaries
- Normalization: "js" → "JavaScript", "py" → "Python"
- Context-aware: looks for "Skills:" sections

### 6. **Importance Weighting**
- **Critical skills (0.8-1.0):** "required", "must have"
- **Preferred skills (0.3-0.6):** "nice to have", "bonus"
- **Default (0.5):** No specific indicator
- Detected from job description context

### 7. **Proficiency Detection**
- **Expert (5+ years):** +20% bonus, keywords like "expert", "advanced"
- **Intermediate (2-4 years):** Baseline, no bonus
- **Beginner (0-1 years):** No penalty, keywords like "basic", "learning"

### 8. **Architecture**
Three-tier:
1. **Frontend:** React SPA with file upload and results display
2. **Backend:** Flask REST API with 6 endpoints
3. **Processing:** NLP pipeline with spaCy and scoring engine

### 9. **Background Processing**
- Spawns Python thread for processing
- API responds immediately (non-blocking)
- Frontend polls status every 1 second
- Real-time progress updates (0-100%)

### 10. **Key Features**
- Multi-format support (TXT, PDF, DOCX)
- Real-time progress tracking
- Detailed explanations for rankings
- CSV export
- Session management (1-hour expiry)

## Common Questions - Quick Answers

**Q: Why Python?**
A: Excellent NLP libraries (spaCy), easy to use, great for ML/AI tasks.

**Q: Why spaCy?**
A: Fast, accurate, pre-trained models, industrial-strength NLP library.

**Q: Why React?**
A: Component-based, efficient updates, large ecosystem, TypeScript support.

**Q: How long does processing take?**
A: 10-30 seconds for 5 resumes, depends on file size and complexity.

**Q: How do you handle concurrent users?**
A: Session-based architecture, thread-safe session manager, background threading.

**Q: Why in-memory storage?**
A: Fast, simple, temporary data (sessions expire), no database setup needed.

**Q: How accurate is the scoring?**
A: Tested with sample data, validated against human expert rankings, tuned weights for balanced results.

**Q: What's the biggest challenge?**
A: Handling skill variations - solved with comprehensive database and normalization.

**Q: How would you improve it?**
A: Add custom ML model, database integration, user accounts, advanced analytics, ATS integration.

**Q: Is it production-ready?**
A: Yes - Docker deployment, error handling, security measures, health checks, logging.

## Processing Pipeline (6 Steps)

1. **Load Documents (5-15%):** Extract text from files
2. **Process Job Description (15-25%):** Extract skills, keywords, importance weights
3. **Process Resumes (25-60%):** Extract skills, keywords, proficiencies for each resume
4. **Calculate Scores (60-75%):** Apply weighted scoring algorithm
5. **Rank Candidates (75-90%):** Sort by score, assign confidence levels
6. **Store Results (90-100%):** Save to session, generate explanations

## API Endpoints

1. **POST /api/upload** - Upload files, get session ID
2. **POST /api/screen** - Start processing
3. **GET /api/status/:id** - Check progress
4. **GET /api/results/:id** - Get ranked candidates
5. **GET /api/export/:id** - Download CSV
6. **GET /health** - Health check

## Key Algorithms

### Cosine Similarity
```
similarity = (A · B) / (||A|| × ||B||)
Range: 0 to 1 (1 = identical)
```

### Weighted Skill Score
```
skill_score = base_match × importance_weight × (1 + proficiency_bonus)
```

### TF-IDF
```
TF = word_count / total_words
IDF = log(total_docs / docs_with_word)
TF-IDF = TF × IDF
```

## Demo Flow

1. Open web interface
2. Drag-and-drop job description + 3+ resumes
3. Click "Start Screening"
4. Watch progress bar (real-time updates)
5. View ranked results
6. Click candidate to see detailed breakdown
7. Export to CSV

## Technical Terms to Know

- **NLP:** Natural Language Processing
- **TF-IDF:** Term Frequency-Inverse Document Frequency
- **Cosine Similarity:** Measure of vector similarity
- **REST API:** Representational State Transfer
- **Session Management:** Tracking user state
- **Background Processing:** Async task execution
- **Containerization:** Docker packaging
- **WSGI:** Web Server Gateway Interface (Gunicorn)
- **SPA:** Single Page Application
- **Normalization:** Converting to standard form

## File Structure

```
project/
├── api/              # Flask backend
├── src/              # NLP processing
├── frontend/         # React frontend
├── data/             # Skills database
├── tests/            # Test files
├── uploads/          # Uploaded files
├── Dockerfile        # Container config
└── docker-compose.yml
```

## Remember for Demo

- Have sample files ready
- Know where to find code examples
- Can explain any component in detail
- Understand trade-offs in decisions
- Be confident but honest about limitations

## If You Don't Know Something

"That's a great question. While I didn't implement [X] in this version, here's how I would approach it: [explain approach]. For this project, I focused on [what you did implement] because [reason]."

---

**Confidence is key! You built this, you understand it. Good luck! 🚀**
