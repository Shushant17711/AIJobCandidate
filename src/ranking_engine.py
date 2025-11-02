"""
Ranking Engine Module

This module provides functionality for ranking candidates based on their scores,
generating explanations for rankings, and comparing candidates.
"""

from typing import List, Dict, Tuple
from src.models import ProcessedResume, CandidateScore, RankedCandidate, JobDescription


class RankingEngine:
    """
    Ranks candidates based on their scores and generates explanations.

    Provides methods to:
    - Rank candidates by score
    - Generate explanations for rankings
    - Assign confidence levels
    - Compare candidates
    """

    def __init__(self):
        """Initialize the ranking engine with confidence thresholds."""
        self.high_confidence_threshold = 75.0
        self.medium_confidence_threshold = 50.0

    def _assign_confidence_level(self, score: float) -> str:
        """
        Assign confidence level based on score.

        Args:
            score: Total score (0-100)

        Returns:
            Confidence level: 'high' (>75), 'medium' (50-75), or 'low' (<50)
        """
        if score > self.high_confidence_threshold:
            return 'high'
        elif score >= self.medium_confidence_threshold:
            return 'medium'
        else:
            return 'low'

    def rank_candidates(
        self,
        resumes: List[ProcessedResume],
        scores: List[CandidateScore]
    ) -> List[RankedCandidate]:
        """
        Rank candidates by score in descending order and assign ranks.

        Args:
            resumes: List of processed resumes
            scores: List of candidate scores (must match resumes by index)

        Returns:
            List of RankedCandidate objects sorted by score (highest first)

        Raises:
            ValueError: If resumes and scores lists have different lengths
        """
        if len(resumes) != len(scores):
            raise ValueError(
                f"Number of resumes ({len(resumes)}) must match number of scores ({len(scores)})"
            )

        if not resumes:
            return []

        # Combine resumes with their scores
        candidates_with_scores = list(zip(resumes, scores))

        # Sort by total score in descending order
        candidates_with_scores.sort(
            key=lambda x: x[1].total_score, reverse=True)

        # Create ranked candidates with assigned ranks
        ranked_candidates = []
        for rank, (resume, score) in enumerate(candidates_with_scores, start=1):
            confidence = self._assign_confidence_level(score.total_score)

            ranked_candidate = RankedCandidate(
                rank=rank,
                resume=resume,
                score=score,
                confidence=confidence,
                explanation=""  # Will be filled by generate_explanation
            )

            ranked_candidates.append(ranked_candidate)

        return ranked_candidates

    def generate_explanation(
        self,
        candidate: RankedCandidate,
        job_desc: JobDescription
    ) -> str:
        """
        Generate a human-readable explanation for a candidate's score and ranking.

        Creates a detailed breakdown including:
        - Overall score and rank
        - Score component breakdown
        - Matched keywords and skills
        - Missing skills
        - Confidence level

        Args:
            candidate: The ranked candidate
            job_desc: The job description used for scoring

        Returns:
            Formatted explanation string
        """
        score = candidate.score
        resume = candidate.resume

        explanation_parts = []

        # Header with rank and overall score
        explanation_parts.append(
            f"Rank #{candidate.rank} - {resume.document.candidate_name}"
        )
        explanation_parts.append(f"Overall Score: {score.total_score:.1f}/100")
        explanation_parts.append(
            f"Confidence Level: {candidate.confidence.upper()}")
        explanation_parts.append("")

        # Score breakdown
        explanation_parts.append("Score Breakdown:")
        explanation_parts.append(
            f"  • Keyword Match: {score.keyword_match_score:.1f}/100")
        explanation_parts.append(
            f"  • Skill Match: {score.skill_match_score:.1f}/100")
        explanation_parts.append(
            f"  • Content Similarity: {score.tfidf_similarity_score:.1f}/100")
        explanation_parts.append("")

        # Matched keywords
        if score.matched_keywords:
            explanation_parts.append(
                f"Matched Keywords ({len(score.matched_keywords)}):"
            )
            # Show top 10 matched keywords
            top_keywords = score.matched_keywords[:10]
            explanation_parts.append(f"  {', '.join(top_keywords)}")
            if len(score.matched_keywords) > 10:
                explanation_parts.append(
                    f"  ... and {len(score.matched_keywords) - 10} more"
                )
        else:
            explanation_parts.append("Matched Keywords: None")
        explanation_parts.append("")

        # Matched skills
        if score.matched_skills:
            explanation_parts.append(
                f"Matched Skills ({len(score.matched_skills)}):"
            )
            explanation_parts.append(f"  {', '.join(score.matched_skills)}")
        else:
            explanation_parts.append("Matched Skills: None")
        explanation_parts.append("")

        # Missing skills
        if score.missing_skills:
            explanation_parts.append(
                f"Missing Skills ({len(score.missing_skills)}):"
            )
            explanation_parts.append(f"  {', '.join(score.missing_skills)}")
        else:
            explanation_parts.append(
                "Missing Skills: None (All required skills present!)")

        return "\n".join(explanation_parts)

    def compare_candidates(
        self,
        candidate1: RankedCandidate,
        candidate2: RankedCandidate
    ) -> str:
        """
        Compare two candidates and highlight key differences.

        Compares:
        - Overall scores
        - Score components
        - Skills (unique to each candidate)
        - Keywords (unique to each candidate)

        Args:
            candidate1: First candidate to compare
            candidate2: Second candidate to compare

        Returns:
            Formatted comparison string highlighting differences
        """
        name1 = candidate1.resume.document.candidate_name
        name2 = candidate2.resume.document.candidate_name

        comparison_parts = []

        # Header
        comparison_parts.append(f"Comparison: {name1} vs {name2}")
        comparison_parts.append("=" * 60)
        comparison_parts.append("")

        # Overall scores
        score_diff = candidate1.score.total_score - candidate2.score.total_score
        comparison_parts.append("Overall Scores:")
        comparison_parts.append(
            f"  {name1}: {candidate1.score.total_score:.1f}/100 (Rank #{candidate1.rank})"
        )
        comparison_parts.append(
            f"  {name2}: {candidate2.score.total_score:.1f}/100 (Rank #{candidate2.rank})"
        )
        comparison_parts.append(f"  Difference: {abs(score_diff):.1f} points")
        comparison_parts.append("")

        # Score component comparison
        comparison_parts.append("Score Components:")
        comparison_parts.append(
            f"  Keyword Match: {candidate1.score.keyword_match_score:.1f} vs "
            f"{candidate2.score.keyword_match_score:.1f}"
        )
        comparison_parts.append(
            f"  Skill Match: {candidate1.score.skill_match_score:.1f} vs "
            f"{candidate2.score.skill_match_score:.1f}"
        )
        comparison_parts.append(
            f"  Content Similarity: {candidate1.score.tfidf_similarity_score:.1f} vs "
            f"{candidate2.score.tfidf_similarity_score:.1f}"
        )
        comparison_parts.append("")

        # Skills comparison
        skills1 = set(s.lower() for s in candidate1.score.matched_skills)
        skills2 = set(s.lower() for s in candidate2.score.matched_skills)

        unique_to_1 = skills1 - skills2
        unique_to_2 = skills2 - skills1
        common_skills = skills1 & skills2

        comparison_parts.append("Skills Comparison:")
        comparison_parts.append(
            f"  Common Skills ({len(common_skills)}): {', '.join(sorted(common_skills)) if common_skills else 'None'}")
        comparison_parts.append(
            f"  Only {name1} has ({len(unique_to_1)}): {', '.join(sorted(unique_to_1)) if unique_to_1 else 'None'}")
        comparison_parts.append(
            f"  Only {name2} has ({len(unique_to_2)}): {', '.join(sorted(unique_to_2)) if unique_to_2 else 'None'}")
        comparison_parts.append("")

        # Missing skills comparison
        missing1 = set(s.lower() for s in candidate1.score.missing_skills)
        missing2 = set(s.lower() for s in candidate2.score.missing_skills)

        comparison_parts.append("Missing Skills:")
        comparison_parts.append(
            f"  {name1}: {', '.join(sorted(missing1)) if missing1 else 'None'}")
        comparison_parts.append(
            f"  {name2}: {', '.join(sorted(missing2)) if missing2 else 'None'}")
        comparison_parts.append("")

        # Confidence levels
        comparison_parts.append("Confidence Levels:")
        comparison_parts.append(f"  {name1}: {candidate1.confidence.upper()}")
        comparison_parts.append(f"  {name2}: {candidate2.confidence.upper()}")

        return "\n".join(comparison_parts)
