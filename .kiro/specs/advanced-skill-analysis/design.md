# Design Document: Advanced Skill Analysis

## Overview

This design extends the existing Resume Screening AI system with three advanced capabilities: intelligent synonym matching, importance weighting, and proficiency level detection. The solution builds upon the current architecture (NLPProcessor, ScoringEngine, SkillNormalizer) by adding new components and enhancing existing ones to provide more nuanced candidate evaluation.

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     API Layer (routes.py)                    │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Enhanced NLP Processor                          │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Skill Extraction + Proficiency Detection            │  │
│  └──────────────────────────────────────────────────────┘  │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│           Skill Analysis System (NEW)                        │
│  ┌──────────────────┐  ┌──────────────────┐                │
│  │ Synonym Manager  │  │ Importance       │                │
│  │                  │  │ Weight Analyzer  │                │
│  └──────────────────┘  └──────────────────┘                │
└────────────────────┬────────────────────────────────────────┘
                     │
┌────────────────────▼────────────────────────────────────────┐
│              Enhanced Scoring Engine                         │
│  ┌──────────────────────────────────────────────────────┐  │
│  │  Weighted Skill Matching + Proficiency Bonus         │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

### Component Relationships

- **SynonymManager**: Manages skill synonym mappings and provides bidirectional lookup
- **ImportanceWeightAnalyzer**: Analyzes job descriptions to assign importance weights to skills
- **ProficiencyDetector**: Analyzes resume context to determine skill proficiency levels
- **Enhanced ScoringEngine**: Incorporates weights and proficiency into scoring calculations

## Components and Interfaces

### 1. SynonymManager

**Purpose**: Manage skill synonym relationships and provide efficient lookup

**Location**: `src/synonym_manager.py`

**Key Methods**:
```python
class SynonymManager:
    def __init__(self, synonyms_db_path: str = None)
    def get_primary_skill(self, skill: str) -> str
    def get_all_synonyms(self, skill: str) -> List[str]
    def are_synonyms(self, skill1: str, skill2: str) -> bool
    def add_synonym_group(self, primary: str, synonyms: List[str]) -> None
    def reload_synonyms(self) -> None
```

**Data Structure**:
```json
{
  "synonym_groups": [
    {
      "primary": "JavaScript",
      "synonyms": ["JS", "ECMAScript", "ES6", "Node.js"]
    },
    {
      "primary": "Kubernetes",
      "synonyms": ["K8s", "K8", "Container Orchestration"]
    }
  ]
}
```

**Design Decisions**:
- Uses bidirectional mapping for O(1) lookup performance
- Supports multi-directional relationships (A→B, B→A)
- Separate from SkillNormalizer to maintain single responsibility
- Hot-reloadable configuration without system restart

### 2. ImportanceWeightAnalyzer

**Purpose**: Analyze job descriptions to assign importance weights to skills

**Location**: `src/importance_weight_analyzer.py`

**Key Methods**:
```python
class ImportanceWeightAnalyzer:
    def __init__(self)
    def analyze_job_description(self, text: str, skills: List[str]) -> Dict[str, float]
    def detect_importance_indicators(self, text: str, skill: str) -> float
    def get_default_weights(self, skills: List[str]) -> Dict[str, float]
```

**Importance Indicators**:
- **Critical (0.8-1.0)**: "required", "must have", "essential", "critical", "mandatory"
- **Preferred (0.3-0.6)**: "preferred", "nice to have", "bonus", "plus", "desired"
- **Default (0.5)**: No explicit indicator

**Algorithm**:
1. For each skill in job description:
   - Search for skill mention in text
   - Extract surrounding context (±50 characters)
   - Check for importance indicators in context
   - Assign weight based on strongest indicator found
2. Return dictionary mapping skill → weight

**Design Decisions**:
- Context-aware analysis (looks at surrounding text)
- Handles multiple mentions (uses highest weight found)
- Provides sensible defaults for skills without indicators
- Configurable indicator patterns via JSON config

### 3. ProficiencyDetector

**Purpose**: Detect skill proficiency levels from resume context

**Location**: `src/proficiency_detector.py`

**Key Methods**:
```python
class ProficiencyDetector:
    def __init__(self)
    def detect_proficiency(self, text: str, skill: str) -> str
    def detect_from_years(self, years: int) -> str
    def detect_from_context(self, context: str) -> str
    def get_proficiency_bonus(self, level: str) -> float
```

**Proficiency Levels**:
- **Expert** (1.2x bonus): "expert", "advanced", "proficient", "led", "architected", "designed", "mentored", 5+ years
- **Intermediate** (1.0x bonus): "intermediate", "experienced", "solid", 2-4 years, or default
- **Beginner** (1.0x bonus): "beginner", "basic", "familiar", "learning", "assisted", "supported", 0-1 years

**Detection Strategy**:
1. **Explicit indicators**: Look for proficiency keywords near skill mentions
2. **Years of experience**: Extract "X years of [skill]" patterns
3. **Action verbs**: Analyze verbs associated with skill (led vs. assisted)
4. **Default**: Assign intermediate if no indicators found

**Design Decisions**:
- Multi-strategy detection (explicit, implicit, years-based)
- Conservative defaults (intermediate) to avoid over-penalizing
- Bonus system rather than penalty (positive reinforcement)
- Context window of ±100 characters for analysis

### 4. Enhanced Data Models

**Location**: `src/models.py`

**New/Modified Classes**:

```python
@dataclass
class SkillMatch:
    """Detailed information about a skill match"""
    job_skill: str
    resume_skill: str
    is_synonym_match: bool
    base_score: float
    importance_weight: float
    proficiency_level: str
    proficiency_bonus: float
    final_score: float

@dataclass
class JobDescription:
    # Existing fields...
    skill_weights: Dict[str, float] = None  # NEW: skill → importance weight

@dataclass
class ProcessedResume:
    # Existing fields...
    skill_proficiencies: Dict[str, str] = None  # NEW: skill → proficiency level

@dataclass
class CandidateScore:
    # Existing fields...
    skill_matches: List[SkillMatch] = None  # NEW: detailed match breakdown
    missing_critical_skills: List[str] = None  # NEW: missing skills with weight > 0.7
```

## Data Models

### Configuration Files

**1. Synonym Database** (`data/synonyms.json`):
```json
{
  "synonym_groups": [
    {
      "primary": "JavaScript",
      "synonyms": ["JS", "ECMAScript", "ES6", "ES2015", "Node.js"]
    },
    {
      "primary": "Kubernetes",
      "synonyms": ["K8s", "K8", "Container Orchestration"]
    },
    {
      "primary": "Machine Learning",
      "synonyms": ["ML", "Statistical Learning", "Predictive Modeling"]
    }
  ]
}
```

**2. Default Importance Weights** (`data/default_weights.json`):
```json
{
  "skill_weights": {
    "Python": 0.7,
    "JavaScript": 0.7,
    "AWS": 0.6,
    "Docker": 0.5,
    "Communication": 0.8
  }
}
```

### Database Schema

No database changes required. All data stored in JSON configuration files.

## Error Handling

### SynonymManager
- **FileNotFoundError**: Log warning, continue with empty synonym map
- **Invalid JSON**: Log error, use empty synonym map
- **Circular references**: Detect and log warning, break cycle

### ImportanceWeightAnalyzer
- **No skills provided**: Return empty dict
- **Invalid weight values**: Clamp to [0.0, 1.0] range
- **Malformed text**: Return default weights (0.5)

### ProficiencyDetector
- **No context found**: Return "intermediate" (default)
- **Conflicting indicators**: Use highest proficiency level found
- **Invalid years**: Ignore and use other detection methods

### ScoringEngine
- **Missing weights**: Use default weight (0.5)
- **Missing proficiency**: Use intermediate (1.0x bonus)
- **Division by zero**: Return 0.0 score

## Testing Strategy

### Unit Tests

**SynonymManager** (`tests/test_synonym_manager.py`):
- Test bidirectional synonym lookup
- Test primary skill resolution
- Test synonym group addition
- Test configuration reload
- Test circular reference handling

**ImportanceWeightAnalyzer** (`tests/test_importance_weight_analyzer.py`):
- Test critical indicator detection
- Test preferred indicator detection
- Test default weight assignment
- Test multiple mentions handling
- Test context extraction

**ProficiencyDetector** (`tests/test_proficiency_detector.py`):
- Test explicit proficiency detection
- Test years-based detection
- Test action verb analysis
- Test default assignment
- Test bonus calculation

**Enhanced ScoringEngine** (`tests/test_scoring_engine_advanced.py`):
- Test weighted skill matching
- Test proficiency bonus application
- Test synonym matching in scoring
- Test missing critical skills detection
- Test detailed match breakdown

### Integration Tests

**End-to-End Workflow** (`tests/test_advanced_skill_analysis.py`):
- Test complete flow: job description → skill extraction → weight analysis → resume processing → proficiency detection → scoring
- Test with various resume formats
- Test with different job description styles
- Verify score improvements over baseline

### Test Data

Create test fixtures with:
- Job descriptions with explicit importance indicators
- Resumes with proficiency indicators
- Skills with known synonyms
- Edge cases (no indicators, conflicting signals)

## API Changes

### Enhanced Endpoints

**POST /api/screen**

Request (unchanged):
```json
{
  "job_description": "...",
  "resumes": [...]
}
```

Response (enhanced):
```json
{
  "results": [
    {
      "candidate_id": "...",
      "total_score": 85.5,
      "skill_match_score": 88.0,
      "skill_matches": [
        {
          "job_skill": "JavaScript",
          "resume_skill": "JS",
          "is_synonym_match": true,
          "base_score": 1.0,
          "importance_weight": 0.8,
          "proficiency_level": "expert",
          "proficiency_bonus": 0.2,
          "final_score": 0.96
        }
      ],
      "missing_critical_skills": ["AWS", "Docker"],
      "matched_skills": ["JavaScript", "Python", "React"],
      "missing_skills": ["AWS", "Docker", "Kubernetes"]
    }
  ]
}
```

**GET /api/synonyms** (NEW):
```json
{
  "synonyms": [
    {
      "primary": "JavaScript",
      "synonyms": ["JS", "ECMAScript", "ES6"]
    }
  ]
}
```

**PUT /api/synonyms** (NEW):
```json
{
  "primary": "JavaScript",
  "synonyms": ["JS", "ECMAScript", "ES6", "Node.js"]
}
```

## Implementation Phases

### Phase 1: Synonym Matching
1. Create SynonymManager class
2. Create synonyms.json configuration
3. Integrate with ScoringEngine
4. Add unit tests
5. Update API response format

### Phase 2: Importance Weighting
1. Create ImportanceWeightAnalyzer class
2. Create default_weights.json configuration
3. Enhance JobDescription model
4. Update ScoringEngine to apply weights
5. Add unit tests

### Phase 3: Proficiency Detection
1. Create ProficiencyDetector class
2. Enhance ProcessedResume model
3. Integrate with NLPProcessor
4. Update ScoringEngine to apply bonuses
5. Add unit tests

### Phase 4: Integration & Testing
1. Create integration tests
2. Update API documentation
3. Add configuration management endpoints
4. Performance testing and optimization

## Performance Considerations

### Optimization Strategies

1. **Synonym Lookup**: Use hash maps for O(1) lookup
2. **Context Extraction**: Limit context window to ±100 characters
3. **Caching**: Cache compiled regex patterns for importance/proficiency detection
4. **Lazy Loading**: Load configurations only when needed

### Expected Performance Impact

- Synonym matching: +5-10ms per resume (negligible)
- Importance analysis: +20-30ms per job description (one-time cost)
- Proficiency detection: +10-15ms per skill per resume
- Overall impact: <100ms additional processing time per resume

### Scalability

- All components are stateless and thread-safe
- Configuration files can be cached in memory
- No database queries required
- Suitable for horizontal scaling

## Security Considerations

1. **Configuration Files**: Validate JSON structure before loading
2. **Input Validation**: Sanitize skill names and text inputs
3. **Resource Limits**: Limit synonym group sizes to prevent memory issues
4. **API Access**: Require authentication for configuration update endpoints

## Migration Strategy

### Backward Compatibility

- All new fields in data models are optional
- Existing API endpoints remain unchanged
- New response fields are additive (won't break existing clients)
- Configuration files have sensible defaults

### Rollout Plan

1. Deploy new code with feature flags disabled
2. Load synonym and weight configurations
3. Enable synonym matching (low risk)
4. Enable importance weighting (medium risk)
5. Enable proficiency detection (medium risk)
6. Monitor performance and accuracy metrics
7. Gradually increase adoption

## Monitoring and Metrics

### Key Metrics

1. **Accuracy Metrics**:
   - Synonym match rate
   - Weight distribution across skills
   - Proficiency detection confidence

2. **Performance Metrics**:
   - Processing time per resume
   - Configuration reload time
   - API response times

3. **Business Metrics**:
   - Score distribution changes
   - Candidate ranking improvements
   - User satisfaction with results

### Logging

- Log all synonym matches for audit trail
- Log importance weights assigned to skills
- Log proficiency levels detected
- Log configuration changes

## Future Enhancements

1. **Machine Learning Integration**: Train models to detect proficiency from context
2. **Industry-Specific Weights**: Different default weights for different industries
3. **Skill Relationships**: Model skill dependencies (e.g., React requires JavaScript)
4. **Certification Detection**: Identify and weight professional certifications
5. **Skill Clustering**: Group related skills for better matching
6. **Temporal Analysis**: Consider skill recency and currency
