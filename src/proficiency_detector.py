"""
Proficiency Detector Module

This module provides functionality for detecting skill proficiency levels
from resume context using explicit keywords, years of experience, and action verbs.
"""

import logging
import re
from typing import Optional, Tuple
from pathlib import Path


logger = logging.getLogger(__name__)


class ProficiencyDetector:
    """
    Detects skill proficiency levels from resume context.

    Analyzes surrounding text for explicit proficiency indicators, years of
    experience, and action verbs to determine expertise level.
    """

    # Proficiency levels
    EXPERT = "expert"
    INTERMEDIATE = "intermediate"
    BEGINNER = "beginner"

    # Explicit proficiency keywords
    EXPERT_KEYWORDS = [
        r'\bexpert\b',
        r'\badvanced\b',
        r'\bproficient\b',
        r'\bmastery\b',
        r'\bmaster\b',
    ]

    INTERMEDIATE_KEYWORDS = [
        r'\bintermediate\b',
        r'\bexperienced\b',
        r'\bsolid\b',
        r'\bcompetent\b',
        r'\bworking\s+knowledge\b',
    ]

    BEGINNER_KEYWORDS = [
        r'\bbeginner\b',
        r'\bbasic\b',
        r'\bfamiliar\b',
        r'\blearning\b',
        r'\bintroductory\b',
        r'\bnovice\b',
        r'\bentry\b',
    ]

    # Action verbs indicating proficiency level
    EXPERT_VERBS = [
        r'\bled\b',
        r'\barchitected\b',
        r'\bdesigned\b',
        r'\bmentored\b',
        r'\bpioneered\b',
        r'\bspearheaded\b',
        r'\bestablished\b',
    ]

    BEGINNER_VERBS = [
        r'\bassisted\b',
        r'\bsupported\b',
        r'\blearned\b',
        r'\bhelped\b',
        r'\bobserved\b',
        r'\bparticipated\b',
        r'\bcontributed\s+to\b',
    ]

    # Years of experience patterns
    YEARS_PATTERN = re.compile(
        r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?(?:experience\s+)?(?:with\s+|in\s+|using\s+)?',
        re.IGNORECASE
    )

    # Context window size (characters before and after skill mention)
    CONTEXT_WINDOW = 100

    # Proficiency bonuses
    PROFICIENCY_BONUSES = {
        EXPERT: 0.2,
        INTERMEDIATE: 0.0,
        BEGINNER: 0.0,
    }

    def __init__(self):
        """Initialize the ProficiencyDetector."""
        # Compile regex patterns for performance
        self._expert_keyword_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.EXPERT_KEYWORDS
        ]
        self._intermediate_keyword_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.INTERMEDIATE_KEYWORDS
        ]
        self._beginner_keyword_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.BEGINNER_KEYWORDS
        ]

        self._expert_verb_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.EXPERT_VERBS
        ]
        self._beginner_verb_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.BEGINNER_VERBS
        ]

        logger.info("ProficiencyDetector initialized")

    def detect_proficiency(self, text: str, skill: str) -> str:
        """
        Detect proficiency level for a skill from resume text.

        Args:
            text: The resume text
            skill: The skill to analyze

        Returns:
            Proficiency level: "expert", "intermediate", or "beginner"
        """
        if not text or not isinstance(text, str):
            logger.warning("Invalid resume text provided")
            return self.INTERMEDIATE

        if not skill or not isinstance(skill, str):
            logger.warning("Invalid skill provided")
            return self.INTERMEDIATE

        # Normalize text for case-insensitive search
        text_lower = text.lower()
        skill_lower = skill.lower()

        # Find all occurrences of the skill in the text
        # For skills with non-word characters, use a simpler pattern
        escaped_skill = re.escape(skill_lower)
        if re.search(r'\W', skill_lower):
            # Skill contains non-word characters (like C++, .NET, etc.)
            # Use word boundary only if the skill starts/ends with word characters
            if skill_lower[0].isalnum():
                pattern_str = r'\b' + escaped_skill
            else:
                pattern_str = escaped_skill

            if skill_lower[-1].isalnum():
                pattern_str += r'\b'
        else:
            # Normal skill name, use word boundaries
            pattern_str = r'\b' + escaped_skill + r'\b'

        skill_pattern = re.compile(pattern_str, re.IGNORECASE)
        matches = list(skill_pattern.finditer(text_lower))

        if not matches:
            # Skill not found in text, return default
            return self.INTERMEDIATE

        # Track the highest proficiency level found across all mentions
        max_proficiency = None
        max_proficiency_score = -1  # Start with -1 so any detected level will be higher
        detection_method = None

        for match in matches:
            # Extract context around the skill mention
            start_pos = max(0, match.start() - self.CONTEXT_WINDOW)
            end_pos = min(len(text_lower), match.end() + self.CONTEXT_WINDOW)
            context = text_lower[start_pos:end_pos]

            # Try multiple detection strategies
            proficiency_from_keywords = self.detect_from_context(context)
            proficiency_from_years = self._detect_from_years_in_context(
                context)
            proficiency_from_verbs = self._detect_from_action_verbs(context)

            # Determine the highest proficiency level from all strategies
            # Filter out None values
            proficiencies = [
                (proficiency_from_keywords, 'keywords'),
                (proficiency_from_years, 'years'),
                (proficiency_from_verbs, 'action_verbs')
            ]

            for prof, method in proficiencies:
                if prof is None:
                    continue

                if prof == self.EXPERT:
                    score = 2
                elif prof == self.BEGINNER:
                    score = 0
                else:
                    score = 1

                if score > max_proficiency_score:
                    max_proficiency_score = score
                    max_proficiency = prof
                    detection_method = method

        # If no proficiency was detected, return default
        if max_proficiency is None:
            logger.debug(
                f"No proficiency indicators found for '{skill}', using default: {self.INTERMEDIATE}")
            return self.INTERMEDIATE

        # Log proficiency detection
        logger.info(
            f"Proficiency detected for '{skill}': {max_proficiency} "
            f"(method: {detection_method}, bonus: {self.get_proficiency_bonus(max_proficiency):.2f})"
        )

        return max_proficiency

    def detect_from_context(self, context: str) -> str:
        """
        Detect proficiency from explicit keywords in context.

        Args:
            context: Text context around skill mention

        Returns:
            Proficiency level based on keywords, or None if none found
        """
        if not context:
            return None

        context_lower = context.lower()

        # Check for expert keywords
        for pattern in self._expert_keyword_patterns:
            if pattern.search(context_lower):
                return self.EXPERT

        # Check for beginner keywords
        for pattern in self._beginner_keyword_patterns:
            if pattern.search(context_lower):
                return self.BEGINNER

        # Check for intermediate keywords
        for pattern in self._intermediate_keyword_patterns:
            if pattern.search(context_lower):
                return self.INTERMEDIATE

        # No explicit keywords found
        return None

    def detect_from_years(self, years: int) -> str:
        """
        Infer proficiency level from years of experience.

        Args:
            years: Number of years of experience

        Returns:
            Proficiency level: "expert" (5+), "intermediate" (2-4), or "beginner" (0-1)
        """
        if not isinstance(years, (int, float)) or years < 0:
            return self.INTERMEDIATE

        if years >= 5:
            return self.EXPERT
        elif years >= 2:
            return self.INTERMEDIATE
        else:
            return self.BEGINNER

    def _detect_from_years_in_context(self, context: str) -> str:
        """
        Extract years of experience from context and infer proficiency.

        Args:
            context: Text context around skill mention

        Returns:
            Proficiency level based on years, or None if not found
        """
        if not context:
            return None

        # Search for years pattern
        match = self.YEARS_PATTERN.search(context)
        if match:
            try:
                years = int(match.group(1))
                return self.detect_from_years(years)
            except (ValueError, IndexError):
                pass

        return None

    def _detect_from_action_verbs(self, context: str) -> str:
        """
        Detect proficiency from action verbs in context.

        Args:
            context: Text context around skill mention

        Returns:
            Proficiency level based on action verbs, or None if none found
        """
        if not context:
            return None

        context_lower = context.lower()

        # Check for expert verbs
        for pattern in self._expert_verb_patterns:
            if pattern.search(context_lower):
                return self.EXPERT

        # Check for beginner verbs
        for pattern in self._beginner_verb_patterns:
            if pattern.search(context_lower):
                return self.BEGINNER

        # No action verbs found
        return None

    def get_proficiency_bonus(self, level: str) -> float:
        """
        Get the score multiplier bonus for a proficiency level.

        Args:
            level: Proficiency level ("expert", "intermediate", or "beginner")

        Returns:
            Bonus multiplier (expert: 0.2, intermediate: 0.0, beginner: 0.0)
        """
        if not level or not isinstance(level, str):
            return self.PROFICIENCY_BONUSES[self.INTERMEDIATE]

        level_lower = level.lower()
        return self.PROFICIENCY_BONUSES.get(level_lower, self.PROFICIENCY_BONUSES[self.INTERMEDIATE])
