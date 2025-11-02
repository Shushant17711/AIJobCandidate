"""
Scoring Engine Module

This module provides functionality for calculating relevance scores between
resumes and job descriptions using keyword matching, skill matching, and TF-IDF similarity.
"""

from typing import List, Tuple, Optional
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.models import ProcessedResume, JobDescription, CandidateScore, SkillMatch
from src.synonym_manager import SynonymManager
from src.proficiency_detector import ProficiencyDetector


class ScoringEngine:
    """
    Calculates relevance scores for resumes against job descriptions.

    Uses a weighted combination of:
    - Keyword matching (40%)
    - Skill matching (40%)
    - TF-IDF similarity (20%)
    """

    def __init__(self, synonym_manager: Optional[SynonymManager] = None):
        """
        Initialize the scoring engine.

        Args:
            synonym_manager: Optional SynonymManager instance for skill synonym matching.
                           If None, creates a new instance with default configuration.
        """
        self.keyword_weight = 0.4
        self.skill_weight = 0.4
        self.tfidf_weight = 0.2
        self.required_skills_bonus = 10.0

        # Initialize SynonymManager
        if synonym_manager is None:
            self.synonym_manager = SynonymManager()
        else:
            self.synonym_manager = synonym_manager

        # Initialize ProficiencyDetector
        self.proficiency_detector = ProficiencyDetector()

    def calculate_keyword_match_score(
        self,
        resume_keywords: List[str],
        job_keywords: List[str]
    ) -> Tuple[float, List[str]]:
        """
        Calculate keyword match score with exact and partial matching.
        Uses improved fuzzy matching for better accuracy.

        Args:
            resume_keywords: List of keywords from the resume
            job_keywords: List of keywords from the job description

        Returns:
            Tuple of (score, matched_keywords) where score is 0-100 and
            matched_keywords is the list of job keywords found in resume
        """
        if not job_keywords:
            return 0.0, []

        if not resume_keywords:
            return 0.0, []

        # Normalize keywords to lowercase for comparison
        resume_kw_lower = set(kw.lower().strip() for kw in resume_keywords)
        job_kw_lower = [kw.lower().strip() for kw in job_keywords]

        matched_keywords = []
        match_scores = []

        for job_kw in job_kw_lower:
            match_score = 0.0
            matched = False

            # Exact match
            if job_kw in resume_kw_lower:
                matched_keywords.append(job_kw)
                match_score = 1.0
                matched = True
            else:
                # Partial match - check if job keyword is substring of resume keyword or vice versa
                for resume_kw in resume_kw_lower:
                    if len(job_kw) > 3 and len(resume_kw) > 3:
                        # For longer keywords, check substring matches
                        if job_kw in resume_kw or resume_kw in job_kw:
                            if not matched:
                                matched_keywords.append(job_kw)
                                match_score = 0.7
                                matched = True
                                break

                    # Check word-level overlap for multi-word keywords
                    job_words = set(job_kw.replace(
                        '-', ' ').replace('/', ' ').split())
                    resume_words = set(resume_kw.replace(
                        '-', ' ').replace('/', ' ').split())

                    # Filter out very short words (likely articles, prepositions)
                    job_words = {w for w in job_words if len(w) > 2}
                    resume_words = {w for w in resume_words if len(w) > 2}

                    if job_words and resume_words:
                        overlap = len(job_words & resume_words)
                        overlap_ratio = overlap / len(job_words)

                        # If significant overlap, consider it a match
                        if overlap_ratio >= 0.6:
                            if not matched:
                                matched_keywords.append(job_kw)
                                match_score = 0.5 + \
                                    (overlap_ratio * 0.3)  # 0.5 to 0.8
                                matched = True
                                break

            match_scores.append(match_score)

        # Calculate weighted score
        if match_scores:
            score = (sum(match_scores) / len(job_kw_lower)) * 100.0
        else:
            score = 0.0

        return score, matched_keywords

    def calculate_skill_match_score(
        self,
        resume_skills: List[str],
        required_skills: List[str],
        skill_weights: Optional[dict] = None,
        skill_proficiencies: Optional[dict] = None
    ) -> Tuple[float, List[str], List[str], List[SkillMatch], List[str]]:
        """
        Calculate skill match score comparing resume skills to required skills.
        Uses exact matching, synonym matching, and fuzzy matching for better accuracy.
        Applies importance weights to prioritize critical skills.

        Args:
            resume_skills: List of skills from the resume (normalized)
            required_skills: List of required skills from job description (normalized)
            skill_weights: Optional dictionary mapping skills to importance weights (0.0-1.0)
            skill_proficiencies: Optional dictionary mapping skills to proficiency levels

        Returns:
            Tuple of (score, matched_skills, missing_skills, skill_matches, missing_critical_skills) where:
            - score is 0-100
            - matched_skills are the required skills found in resume
            - missing_skills are the required skills not found in resume
            - skill_matches is a list of SkillMatch objects with detailed breakdown
            - missing_critical_skills are the missing skills with importance_weight > 0.7
        """
        if not required_skills:
            return 0.0, [], [], [], []

        if not resume_skills:
            # When no resume skills, all required skills are missing
            # Identify which ones are critical
            missing_critical = []
            if skill_weights:
                for skill in required_skills:
                    weight = skill_weights.get(skill.lower().strip(), 0.5)
                    if weight > 0.7:
                        missing_critical.append(skill.lower().strip())
            return 0.0, [], [s.lower().strip() for s in required_skills], [], missing_critical

        # Normalize to lowercase for comparison
        resume_skills_lower = set(skill.lower().strip()
                                  for skill in resume_skills)
        required_skills_lower = [skill.lower().strip()
                                 for skill in required_skills]

        # Default weight if not provided
        if skill_weights is None:
            skill_weights = {}

        # Default proficiencies if not provided
        if skill_proficiencies is None:
            skill_proficiencies = {}

        matched_skills = []
        missing_skills = []
        skill_matches = []
        weighted_match_scores = []
        total_weight = 0.0

        for req_skill in required_skills_lower:
            matched = False
            base_score = 0.0
            matched_resume_skill = None
            is_synonym_match = False

            # Get importance weight for this skill (default to 0.5 if not specified)
            importance_weight = skill_weights.get(req_skill, 0.5)
            total_weight += importance_weight

            # Exact match
            if req_skill in resume_skills_lower:
                matched_skills.append(req_skill)
                base_score = 1.0
                matched = True
                matched_resume_skill = req_skill
            else:
                # Check for synonym matches
                for resume_skill in resume_skills_lower:
                    if self.synonym_manager.are_synonyms(req_skill, resume_skill):
                        # Treat synonym matches as equivalent to exact matches
                        matched_skills.append(req_skill)
                        base_score = 1.0
                        matched = True
                        matched_resume_skill = resume_skill
                        is_synonym_match = True
                        break

                # If no synonym match, try fuzzy matching
                if not matched:
                    # Fuzzy matching - check if required skill is part of resume skill or vice versa
                    for resume_skill in resume_skills_lower:
                        # Check substring matches (e.g., "react" matches "react.js")
                        if req_skill in resume_skill or resume_skill in req_skill:
                            # Give partial credit for substring matches
                            if not matched:
                                matched_skills.append(req_skill)
                                base_score = 0.8
                                matched = True
                                matched_resume_skill = resume_skill
                                break

                        # Check for common abbreviations and variations
                        # (e.g., "js" and "javascript", "k8s" and "kubernetes")
                        req_words = set(req_skill.replace(
                            '-', ' ').replace('/', ' ').split())
                        resume_words = set(resume_skill.replace(
                            '-', ' ').replace('/', ' ').split())

                        # If there's significant word overlap, consider it a partial match
                        if req_words and resume_words:
                            overlap = len(req_words & resume_words)
                            if overlap > 0 and overlap >= len(req_words) * 0.5:
                                if not matched:
                                    matched_skills.append(req_skill)
                                    base_score = 0.6
                                    matched = True
                                    matched_resume_skill = resume_skill
                                    break

            if not matched:
                missing_skills.append(req_skill)

            # Get proficiency level and bonus (default to intermediate with no bonus)
            proficiency_level = skill_proficiencies.get(
                req_skill, 'intermediate')
            proficiency_bonus = self.proficiency_detector.get_proficiency_bonus(
                proficiency_level)

            # Calculate final score: base_score * importance_weight * (1 + proficiency_bonus)
            final_score = base_score * \
                importance_weight * (1 + proficiency_bonus)
            weighted_match_scores.append(final_score)

            # Create SkillMatch object
            skill_match = SkillMatch(
                job_skill=req_skill,
                resume_skill=matched_resume_skill if matched_resume_skill else "",
                is_synonym_match=is_synonym_match,
                base_score=base_score,
                importance_weight=importance_weight,
                proficiency_level=proficiency_level,
                proficiency_bonus=proficiency_bonus,
                final_score=final_score
            )
            skill_matches.append(skill_match)

        # Calculate weighted score
        # Normalize by total weight to keep score in 0-100 range
        if total_weight > 0:
            score = (sum(weighted_match_scores) / total_weight) * 100.0
        else:
            score = 0.0

        # Identify missing critical skills (importance_weight > 0.7)
        missing_critical_skills = []
        for skill in missing_skills:
            weight = skill_weights.get(skill, 0.5)
            if weight > 0.7:
                missing_critical_skills.append(skill)

        return score, matched_skills, missing_skills, skill_matches, missing_critical_skills

    def calculate_tfidf_similarity(
        self,
        resume_text: str,
        job_text: str
    ) -> float:
        """
        Calculate TF-IDF cosine similarity between resume and job description.

        Args:
            resume_text: Raw text from the resume
            job_text: Raw text from the job description

        Returns:
            Similarity score from 0-100
        """
        if not resume_text or not resume_text.strip():
            return 0.0

        if not job_text or not job_text.strip():
            return 0.0

        try:
            # Create TF-IDF vectorizer
            vectorizer = TfidfVectorizer(
                lowercase=True,
                stop_words='english',
                max_features=1000
            )

            # Fit and transform both texts
            tfidf_matrix = vectorizer.fit_transform([job_text, resume_text])

            # Calculate cosine similarity
            similarity = cosine_similarity(
                tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]

            # Convert to 0-100 scale
            score = similarity * 100.0

            return score

        except Exception:
            # If TF-IDF calculation fails, return 0
            return 0.0

    def calculate_score(
        self,
        resume: ProcessedResume,
        job_desc: JobDescription
    ) -> CandidateScore:
        """
        Calculate overall candidate score combining all scoring components.

        Combines keyword matching (40%), skill matching (40%), and TF-IDF similarity (20%).
        Adds bonus if all required skills are present.

        Args:
            resume: Processed resume with extracted information
            job_desc: Job description with requirements

        Returns:
            CandidateScore object with total score and component breakdowns
        """
        import time
        import logging

        logger = logging.getLogger(__name__)
        start_time = time.time()

        # Calculate keyword match score
        keyword_start = time.time()
        keyword_score, matched_keywords = self.calculate_keyword_match_score(
            resume.keywords,
            job_desc.keywords
        )
        keyword_time = time.time() - keyword_start

        # Calculate skill match score with importance weights and proficiency levels
        skill_start = time.time()
        skill_weights = job_desc.skill_weights if job_desc.skill_weights else {}
        skill_proficiencies = resume.skill_proficiencies if resume.skill_proficiencies else {}
        skill_score, matched_skills, missing_skills, skill_matches, missing_critical_skills = self.calculate_skill_match_score(
            resume.skills,
            job_desc.required_skills,
            skill_weights=skill_weights,
            skill_proficiencies=skill_proficiencies
        )
        skill_time = time.time() - skill_start

        # Calculate TF-IDF similarity
        tfidf_start = time.time()
        tfidf_score = self.calculate_tfidf_similarity(
            resume.document.raw_text,
            job_desc.raw_text
        )
        tfidf_time = time.time() - tfidf_start

        # Calculate weighted total score
        total_score = (
            self.keyword_weight * keyword_score +
            self.skill_weight * skill_score +
            self.tfidf_weight * tfidf_score
        )

        # Add bonus if all required skills are present
        bonus_applied = False
        if job_desc.required_skills and not missing_skills:
            total_score += self.required_skills_bonus
            bonus_applied = True

        # Normalize to 0-100 range (clamp)
        total_score = max(0.0, min(100.0, total_score))

        elapsed_time = time.time() - start_time

        # Count synonym matches
        synonym_match_count = sum(
            1 for sm in skill_matches if sm.is_synonym_match)

        # Log scoring performance and results
        logger.info(
            f"Scoring completed in {elapsed_time:.3f}s "
            f"(keyword: {keyword_time:.3f}s, skill: {skill_time:.3f}s, tfidf: {tfidf_time:.3f}s). "
            f"Total score: {total_score:.2f}, "
            f"Skills: {len(matched_skills)}/{len(job_desc.required_skills)} matched "
            f"({synonym_match_count} via synonyms), "
            f"{len(missing_critical_skills)} critical missing"
        )

        # Log synonym matches in detail
        if synonym_match_count > 0:
            synonym_pairs = [
                f"{sm.resume_skill}->{sm.job_skill}"
                for sm in skill_matches
                if sm.is_synonym_match
            ]
            logger.debug(f"Synonym matches: {', '.join(synonym_pairs)}")

        # Log missing critical skills
        if missing_critical_skills:
            logger.warning(
                f"Missing critical skills: {', '.join(missing_critical_skills)}"
            )

        # Create and return CandidateScore object
        return CandidateScore(
            total_score=total_score,
            keyword_match_score=keyword_score,
            skill_match_score=skill_score,
            tfidf_similarity_score=tfidf_score,
            matched_keywords=matched_keywords,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            skill_matches=skill_matches,
            missing_critical_skills=missing_critical_skills
        )
