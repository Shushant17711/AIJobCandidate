"""
Data models for the Resume Screening AI system.

This module defines the core data structures used throughout the application
for representing resumes, job descriptions, scores, and ranked candidates.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class SkillMatch:
    """
    Represents detailed information about a skill match between job description and resume.

    Attributes:
        job_skill: The skill term from the job description
        resume_skill: The skill term found in the resume
        is_synonym_match: Whether the match was made through synonym detection
        base_score: The base match score before applying weights and bonuses
        importance_weight: The importance weight of the skill (0.0-1.0)
        proficiency_level: The detected proficiency level (beginner, intermediate, expert)
        proficiency_bonus: The bonus multiplier applied for proficiency (0.0-0.2)
        final_score: The final weighted score after applying all factors
    """
    job_skill: str
    resume_skill: str
    is_synonym_match: bool
    base_score: float
    importance_weight: float
    proficiency_level: str
    proficiency_bonus: float
    final_score: float

    def __post_init__(self):
        """Validate skill match data."""
        if not self.job_skill:
            raise ValueError("job_skill cannot be empty")
        # resume_skill can be empty for missing skills (no match found)

        # Validate score ranges
        if not 0 <= self.base_score <= 1:
            raise ValueError(
                f"base_score must be between 0 and 1, got {self.base_score}")
        if not 0 <= self.importance_weight <= 1:
            raise ValueError(
                f"importance_weight must be between 0 and 1, got {self.importance_weight}")
        if not 0 <= self.proficiency_bonus <= 1:
            raise ValueError(
                f"proficiency_bonus must be between 0 and 1, got {self.proficiency_bonus}")
        if not 0 <= self.final_score <= 2:
            raise ValueError(
                f"final_score must be between 0 and 2, got {self.final_score}")

        # Validate proficiency level
        valid_levels = ['beginner', 'intermediate', 'expert']
        if self.proficiency_level.lower() not in valid_levels:
            raise ValueError(
                f"proficiency_level must be one of {valid_levels}, got '{self.proficiency_level}'"
            )

        # Normalize proficiency level to lowercase
        self.proficiency_level = self.proficiency_level.lower()


@dataclass
class ResumeDocument:
    """
    Represents a raw resume document loaded from a file.

    Attributes:
        file_path: Path to the resume file
        candidate_name: Name of the candidate (extracted from filename or content)
        raw_text: Unprocessed text content of the resume
        file_format: File extension/format (txt, pdf, docx)
    """
    file_path: str
    candidate_name: str
    raw_text: str
    file_format: str

    def __post_init__(self):
        """Validate required fields are not empty."""
        if not self.file_path:
            raise ValueError("file_path cannot be empty")
        if not self.candidate_name:
            raise ValueError("candidate_name cannot be empty")
        if not self.raw_text:
            raise ValueError("raw_text cannot be empty")
        if not self.file_format:
            raise ValueError("file_format cannot be empty")

        # Validate file format
        valid_formats = ['txt', 'pdf', 'docx']
        if self.file_format.lower() not in valid_formats:
            raise ValueError(
                f"file_format must be one of {valid_formats}, got '{self.file_format}'")


@dataclass
class ProcessedResume:
    """
    Represents a resume after NLP processing and entity extraction.

    Attributes:
        document: The original resume document
        entities: Dictionary mapping entity types to lists of extracted entities
                 (e.g., {'PERSON': [...], 'ORG': [...], 'SKILL': [...]})
        skills: List of normalized skills extracted from the resume
        keywords: List of important keywords/phrases from the resume
        experience_years: Number of years of experience (if mentioned)
        skill_proficiencies: Dictionary mapping skills to proficiency levels
                            (e.g., {'Python': 'expert', 'JavaScript': 'intermediate'})
    """
    document: ResumeDocument
    entities: Dict[str, List[str]] = field(default_factory=dict)
    skills: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    experience_years: Optional[int] = None
    skill_proficiencies: Optional[Dict[str, str]] = None

    def __post_init__(self):
        """Validate processed resume data."""
        if not isinstance(self.document, ResumeDocument):
            raise TypeError("document must be a ResumeDocument instance")

        if self.experience_years is not None:
            if not isinstance(self.experience_years, int):
                raise TypeError("experience_years must be an integer or None")
            if self.experience_years < 0:
                raise ValueError("experience_years cannot be negative")


@dataclass
class JobDescription:
    """
    Represents a job description with extracted requirements.

    Attributes:
        raw_text: Original job description text
        required_skills: List of skills required for the position
        keywords: Important keywords/phrases from the job description
        entities: Dictionary of extracted entities from the job description
        skill_weights: Dictionary mapping skills to importance weights (0.0-1.0)
                      (e.g., {'Python': 0.8, 'JavaScript': 0.5})
    """
    raw_text: str
    required_skills: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)
    entities: Dict[str, List[str]] = field(default_factory=dict)
    skill_weights: Optional[Dict[str, float]] = None

    def __post_init__(self):
        """Validate job description data."""
        if not self.raw_text:
            raise ValueError("raw_text cannot be empty")

        # Validate minimum word count (Requirement 1.4)
        word_count = len(self.raw_text.split())
        if word_count < 10:
            raise ValueError(
                f"Job description must contain at least 10 words, got {word_count}")


@dataclass
class CandidateScore:
    """
    Represents the scoring results for a candidate.

    Attributes:
        total_score: Overall score from 0-100
        keyword_match_score: Score based on keyword matching
        skill_match_score: Score based on skill matching
        tfidf_similarity_score: Score based on TF-IDF cosine similarity
        matched_keywords: List of keywords from job description found in resume
        matched_skills: List of required skills possessed by candidate
        missing_skills: List of required skills not found in resume
        skill_matches: Detailed breakdown of each skill match with weights and bonuses
        missing_critical_skills: List of missing skills with importance weight > 0.7
    """
    total_score: float
    keyword_match_score: float
    skill_match_score: float
    tfidf_similarity_score: float
    matched_keywords: List[str] = field(default_factory=list)
    matched_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    skill_matches: Optional[List['SkillMatch']] = None
    missing_critical_skills: Optional[List[str]] = None

    def __post_init__(self):
        """Validate score values are within valid ranges."""
        # Validate all scores are between 0 and 100
        scores = [
            ('total_score', self.total_score),
            ('keyword_match_score', self.keyword_match_score),
            ('skill_match_score', self.skill_match_score),
            ('tfidf_similarity_score', self.tfidf_similarity_score)
        ]

        for score_name, score_value in scores:
            if not isinstance(score_value, (int, float)):
                raise TypeError(f"{score_name} must be a number")
            if not 0 <= score_value <= 100:
                raise ValueError(
                    f"{score_name} must be between 0 and 100, got {score_value}")


@dataclass
class RankedCandidate:
    """
    Represents a candidate with ranking information and explanation.

    Attributes:
        rank: Position in the ranked list (1-based)
        resume: The processed resume data
        score: The candidate's scoring details
        confidence: Confidence level of the ranking ('low', 'medium', 'high')
        explanation: Human-readable explanation of the score and ranking
    """
    rank: int
    resume: ProcessedResume
    score: CandidateScore
    confidence: str
    explanation: str = ""

    def __post_init__(self):
        """Validate ranked candidate data."""
        if not isinstance(self.rank, int) or self.rank < 1:
            raise ValueError("rank must be a positive integer")

        if not isinstance(self.resume, ProcessedResume):
            raise TypeError("resume must be a ProcessedResume instance")

        if not isinstance(self.score, CandidateScore):
            raise TypeError("score must be a CandidateScore instance")

        # Validate confidence level
        valid_confidence_levels = ['low', 'medium', 'high']
        if self.confidence.lower() not in valid_confidence_levels:
            raise ValueError(
                f"confidence must be one of {valid_confidence_levels}, got '{self.confidence}'"
            )

        # Normalize confidence to lowercase
        self.confidence = self.confidence.lower()
