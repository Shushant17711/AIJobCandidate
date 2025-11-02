"""
Data serialization utilities for converting internal models to API responses.
Handles conversion of RankedCandidate and CandidateScore objects to JSON-serializable dictionaries.
"""

import csv
import io
from datetime import datetime
from typing import List, Dict, Any
from src.models import RankedCandidate, CandidateScore


def serialize_skill_match(skill_match) -> Dict[str, Any]:
    """
    Convert SkillMatch object to JSON-serializable dictionary.

    Args:
        skill_match: SkillMatch object to serialize

    Returns:
        Dictionary with skill match details
    """
    return {
        'jobSkill': skill_match.job_skill,
        'resumeSkill': skill_match.resume_skill,
        'isSynonymMatch': skill_match.is_synonym_match,
        'baseScore': round(skill_match.base_score, 2),
        'importanceWeight': round(skill_match.importance_weight, 2),
        'proficiencyLevel': skill_match.proficiency_level,
        'proficiencyBonus': round(skill_match.proficiency_bonus, 2),
        'finalScore': round(skill_match.final_score, 2)
    }


def serialize_candidate_score(score: CandidateScore) -> Dict[str, Any]:
    """
    Convert CandidateScore object to JSON-serializable dictionary.

    Args:
        score: CandidateScore object to serialize

    Returns:
        Dictionary with score data
    """
    result = {
        'totalScore': round(score.total_score, 1),
        'keywordScore': round(score.keyword_match_score, 1),
        'skillScore': round(score.skill_match_score, 1),
        'tfidfScore': round(score.tfidf_similarity_score, 1),
        'matchedKeywords': score.matched_keywords,
        'matchedSkills': score.matched_skills,
        'missingSkills': score.missing_skills
    }

    # Add new optional fields for backward compatibility
    if score.skill_matches is not None:
        result['skillMatches'] = [
            serialize_skill_match(match) for match in score.skill_matches
        ]

    if score.missing_critical_skills is not None:
        result['missingCriticalSkills'] = score.missing_critical_skills

    return result


def serialize_ranked_candidate(candidate: RankedCandidate) -> Dict[str, Any]:
    """
    Convert RankedCandidate object to JSON-serializable dictionary.

    Args:
        candidate: RankedCandidate object to serialize

    Returns:
        Dictionary with candidate data including all score details
    """
    result = {
        'rank': candidate.rank,
        'candidateName': candidate.resume.document.candidate_name,
        'totalScore': round(candidate.score.total_score, 1),
        'confidence': candidate.confidence,
        'keywordScore': round(candidate.score.keyword_match_score, 1),
        'skillScore': round(candidate.score.skill_match_score, 1),
        'tfidfScore': round(candidate.score.tfidf_similarity_score, 1),
        'matchedKeywords': candidate.score.matched_keywords,
        'matchedSkills': candidate.score.matched_skills,
        'missingSkills': candidate.score.missing_skills,
        'experienceYears': candidate.resume.experience_years,
        'explanation': candidate.explanation
    }

    # Add new optional fields for backward compatibility
    if candidate.score.skill_matches is not None:
        result['skillMatches'] = [
            serialize_skill_match(match) for match in candidate.score.skill_matches
        ]

    if candidate.score.missing_critical_skills is not None:
        result['missingCriticalSkills'] = candidate.score.missing_critical_skills

    return result


def generate_csv_from_candidates(candidates: List[RankedCandidate]) -> str:
    """
    Generate CSV content from list of ranked candidates.

    Args:
        candidates: List of RankedCandidate objects

    Returns:
        CSV content as string
    """
    # Create in-memory string buffer
    output = io.StringIO()

    # Define CSV columns
    fieldnames = [
        'Rank',
        'Candidate Name',
        'Total Score',
        'Keyword Score',
        'Skill Score',
        'TF-IDF Score',
        'Confidence',
        'Matched Skills',
        'Missing Skills',
        'Experience Years'
    ]

    # Create CSV writer
    writer = csv.DictWriter(output, fieldnames=fieldnames)
    writer.writeheader()

    # Write candidate data
    for candidate in candidates:
        writer.writerow({
            'Rank': candidate.rank,
            'Candidate Name': candidate.resume.document.candidate_name,
            'Total Score': round(candidate.score.total_score, 1),
            'Keyword Score': round(candidate.score.keyword_match_score, 1),
            'Skill Score': round(candidate.score.skill_match_score, 1),
            'TF-IDF Score': round(candidate.score.tfidf_similarity_score, 1),
            'Confidence': candidate.confidence,
            'Matched Skills': ', '.join(candidate.score.matched_skills),
            'Missing Skills': ', '.join(candidate.score.missing_skills),
            'Experience Years': candidate.resume.experience_years if candidate.resume.experience_years is not None else 'N/A'
        })

    # Get CSV content
    csv_content = output.getvalue()
    output.close()

    return csv_content


def generate_csv_filename() -> str:
    """
    Generate timestamped filename for CSV export.

    Returns:
        Filename in format: resume_screening_results_YYYYMMDD_HHMMSS.csv
    """
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    return f'resume_screening_results_{timestamp}.csv'
