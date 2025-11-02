"""
Results Presenter Module

This module provides functionality for displaying and exporting candidate rankings.
"""

import csv
from typing import List, Optional
from src.models import RankedCandidate


class ResultsPresenter:
    """
    Presents candidate rankings in various formats.

    Provides methods to:
    - Display rankings in a formatted table
    - Display detailed candidate information
    - Export results to CSV
    """

    def __init__(self, use_colors: bool = True):
        """
        Initialize the results presenter.

        Args:
            use_colors: Whether to use color formatting in console output
        """
        self.use_colors = use_colors
        self._colors_available = False

        # Try to import colorama for colored output
        if use_colors:
            try:
                import colorama
                colorama.init(autoreset=True)
                self._colors_available = True
                self._colorama = colorama
            except ImportError:
                self._colors_available = False

    def _colorize(self, text: str, color: str) -> str:
        """
        Apply color to text if colors are available.

        Args:
            text: Text to colorize
            color: Color name ('green', 'yellow', 'red', 'cyan', 'bright')

        Returns:
            Colored text if colors available, otherwise plain text
        """
        if not self._colors_available:
            return text

        color_map = {
            'green': self._colorama.Fore.GREEN,
            'yellow': self._colorama.Fore.YELLOW,
            'red': self._colorama.Fore.RED,
            'cyan': self._colorama.Fore.CYAN,
            'bright': self._colorama.Style.BRIGHT,
        }

        color_code = color_map.get(color.lower(), '')
        return f"{color_code}{text}{self._colorama.Style.RESET_ALL}" if color_code else text

    def display_rankings(self, ranked_candidates: List[RankedCandidate]) -> None:
        """
        Display candidates in a formatted table with rank, name, score, and top keywords.

        Shows:
        - Rank
        - Candidate name
        - Overall score
        - Confidence level
        - Top 5 matching keywords

        Args:
            ranked_candidates: List of ranked candidates to display
        """
        if not ranked_candidates:
            print("No candidates to display.")
            return

        # Header
        print("\n" + "=" * 100)
        print(self._colorize("CANDIDATE RANKINGS", 'bright'))
        print("=" * 100)

        # Table header
        header = f"{'Rank':<6} {'Name':<25} {'Score':<8} {'Confidence':<12} {'Top Keywords'}"
        print(self._colorize(header, 'cyan'))
        print("-" * 100)

        # Display each candidate
        for candidate in ranked_candidates:
            rank = candidate.rank
            # Truncate if too long
            name = candidate.resume.document.candidate_name[:24]
            score = candidate.score.total_score
            confidence = candidate.confidence.upper()

            # Get top 5 keywords
            top_keywords = candidate.score.matched_keywords[:5]
            keywords_str = ", ".join(top_keywords) if top_keywords else "None"

            # Color code based on confidence
            if candidate.confidence == 'high':
                score_str = self._colorize(f"{score:.1f}", 'green')
                conf_str = self._colorize(confidence, 'green')
            elif candidate.confidence == 'medium':
                score_str = self._colorize(f"{score:.1f}", 'yellow')
                conf_str = self._colorize(confidence, 'yellow')
            else:
                score_str = self._colorize(f"{score:.1f}", 'red')
                conf_str = self._colorize(confidence, 'red')

            # Format row
            print(
                f"{rank:<6} {name:<25} {score_str:<8} {conf_str:<12} {keywords_str}")

        print("=" * 100)
        print(f"\nTotal candidates: {len(ranked_candidates)}")
        print()

    def display_candidate_details(self, candidate: RankedCandidate) -> None:
        """
        Display full candidate information and explanation.

        Shows:
        - Candidate name and rank
        - Overall score and confidence
        - Score breakdown
        - Matched keywords
        - Matched skills
        - Missing skills
        - Experience (if available)

        Args:
            candidate: The ranked candidate to display
        """
        print("\n" + "=" * 80)
        print(self._colorize(
            f"CANDIDATE DETAILS - {candidate.resume.document.candidate_name}", 'bright'))
        print("=" * 80)

        # Basic information
        print(f"\nRank: #{candidate.rank}")
        print(f"Overall Score: {candidate.score.total_score:.1f}/100")
        print(f"Confidence Level: {candidate.confidence.upper()}")

        # Experience
        if candidate.resume.experience_years is not None:
            print(f"Years of Experience: {candidate.resume.experience_years}")

        # Score breakdown
        print(f"\n{self._colorize('Score Breakdown:', 'cyan')}")
        print(
            f"  • Keyword Match Score: {candidate.score.keyword_match_score:.1f}/100")
        print(
            f"  • Skill Match Score: {candidate.score.skill_match_score:.1f}/100")
        print(
            f"  • Content Similarity Score: {candidate.score.tfidf_similarity_score:.1f}/100")

        # Matched keywords
        print(
            f"\n{self._colorize('Matched Keywords:', 'cyan')} ({len(candidate.score.matched_keywords)})")
        if candidate.score.matched_keywords:
            # Display in rows of 5
            keywords = candidate.score.matched_keywords
            for i in range(0, len(keywords), 5):
                row = keywords[i:i+5]
                print(f"  {', '.join(row)}")
        else:
            print("  None")

        # Matched skills
        print(
            f"\n{self._colorize('Matched Skills:', 'cyan')} ({len(candidate.score.matched_skills)})")
        if candidate.score.matched_skills:
            print(f"  {', '.join(candidate.score.matched_skills)}")
        else:
            print("  None")

        # Missing skills
        print(
            f"\n{self._colorize('Missing Skills:', 'cyan')} ({len(candidate.score.missing_skills)})")
        if candidate.score.missing_skills:
            print(
                f"  {self._colorize(', '.join(candidate.score.missing_skills), 'red')}")
        else:
            print(
                f"  {self._colorize('None - All required skills present!', 'green')}")

        # Extracted entities (if available)
        if candidate.resume.entities:
            print(f"\n{self._colorize('Extracted Information:', 'cyan')}")
            for entity_type, entities in candidate.resume.entities.items():
                if entities:
                    print(f"  • {entity_type}: {', '.join(entities[:5])}")

        print("\n" + "=" * 80 + "\n")

    def export_to_csv(
        self,
        ranked_candidates: List[RankedCandidate],
        output_path: str
    ) -> None:
        """
        Export ranked candidates to a CSV file.

        CSV includes:
        - Rank
        - Candidate Name
        - Overall Score
        - Confidence Level
        - Keyword Match Score
        - Skill Match Score
        - TF-IDF Similarity Score
        - Matched Keywords (comma-separated)
        - Matched Skills (comma-separated)
        - Missing Skills (comma-separated)
        - Experience Years

        Args:
            ranked_candidates: List of ranked candidates to export
            output_path: Path to the output CSV file

        Raises:
            IOError: If file cannot be written
        """
        if not ranked_candidates:
            raise ValueError("Cannot export empty candidate list")

        # Define CSV headers
        headers = [
            'Rank',
            'Candidate Name',
            'Overall Score',
            'Confidence Level',
            'Keyword Match Score',
            'Skill Match Score',
            'TF-IDF Similarity Score',
            'Matched Keywords',
            'Matched Skills',
            'Missing Skills',
            'Experience Years'
        ]

        try:
            with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)

                # Write header
                writer.writerow(headers)

                # Write candidate data
                for candidate in ranked_candidates:
                    row = [
                        candidate.rank,
                        candidate.resume.document.candidate_name,
                        f"{candidate.score.total_score:.2f}",
                        candidate.confidence.upper(),
                        f"{candidate.score.keyword_match_score:.2f}",
                        f"{candidate.score.skill_match_score:.2f}",
                        f"{candidate.score.tfidf_similarity_score:.2f}",
                        "; ".join(candidate.score.matched_keywords),
                        "; ".join(candidate.score.matched_skills),
                        "; ".join(candidate.score.missing_skills),
                        candidate.resume.experience_years if candidate.resume.experience_years is not None else ''
                    ]
                    writer.writerow(row)

            print(
                f"\n{self._colorize('✓', 'green')} Results exported successfully to: {output_path}")
            print(f"  Total candidates exported: {len(ranked_candidates)}\n")

        except IOError as e:
            raise IOError(
                f"Failed to write CSV file to {output_path}: {str(e)}")
