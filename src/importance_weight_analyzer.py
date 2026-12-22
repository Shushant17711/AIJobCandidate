"""
Importance Weight Analyzer Module

This module provides functionality for analyzing job descriptions to assign
importance weights to skills based on contextual indicators.
"""

import json
import logging
import re
from typing import Dict, List, Optional
from pathlib import Path

from src.config_validator import ConfigValidator


logger = logging.getLogger(__name__)


class ImportanceWeightAnalyzer:
    """
    Analyzes job descriptions to assign importance weights to skills.

    Detects contextual indicators like "required", "must have", "preferred"
    to determine the criticality of each skill for a position.
    """

    # Critical indicators (weight 0.8-1.0)
    CRITICAL_INDICATORS = [
        r'\brequired\b',
        r'\bmust\s+have\b',
        r'\bessential\b',
        r'\bcritical\b',
        r'\bmandatory\b',
        r'\bnecessary\b',
        r'\bneeded\b',
    ]

    # Preferred indicators (weight 0.3-0.6)
    PREFERRED_INDICATORS = [
        r'\bpreferred\b',
        r'\bnice\s+to\s+have\b',
        r'\bbonus\b',
        r'\bplus\b',
        r'\bdesired\b',
        r'\boptional\b',
        r'\ba\s+plus\b',
    ]

    # Default weight for skills without indicators
    DEFAULT_WEIGHT = 0.5

    # Context window size (characters before and after skill mention)
    CONTEXT_WINDOW = 50

    def __init__(self, default_weights_path: Optional[str] = None):
        """
        Initialize the ImportanceWeightAnalyzer.

        Args:
            default_weights_path: Path to JSON file containing default skill weights.
                                 If None, uses 'data/default_weights.json'
        """
        if default_weights_path is None:
            default_weights_path = str(
                Path(__file__).resolve().parent.parent / "data" / "default_weights.json")

        self.default_weights_path = default_weights_path
        self._default_weights: Dict[str, float] = {}

        # Compile regex patterns for performance
        self._critical_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.CRITICAL_INDICATORS
        ]
        self._preferred_patterns = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.PREFERRED_INDICATORS
        ]

        # Load default weights
        self._load_default_weights()

    def _load_default_weights(self) -> None:
        """
        Load default skill weights from configuration file.

        Handles missing files and invalid JSON gracefully.
        Validates configuration against JSON schema.
        """
        self._default_weights.clear()

        # Validate and load the configuration file
        is_valid, data, errors = ConfigValidator.validate_json_file(
            self.default_weights_path,
            ConfigValidator.validate_weights
        )

        if not is_valid:
            ConfigValidator.log_validation_errors(
                self.default_weights_path, errors)
            logger.warning(
                f"Using fallback weight of {self.DEFAULT_WEIGHT} due to validation "
                f"errors in {self.default_weights_path}"
            )
            return

        if data is None:
            logger.warning(
                f"Default weights file not found: {self.default_weights_path}. "
                f"Using fallback weight of {self.DEFAULT_WEIGHT}."
            )
            return

        try:
            skill_weights = data['skill_weights']

            # Load and validate weights
            for skill, weight in skill_weights.items():
                # Skip comment fields (starting with underscore)
                if skill.startswith("_"):
                    continue

                # Clamp weight to [0.0, 1.0] range (should already be valid from schema)
                clamped_weight = max(0.0, min(1.0, float(weight)))
                if clamped_weight != weight:
                    logger.warning(
                        f"Weight for skill '{skill}' clamped from {weight} to {clamped_weight}"
                    )

                self._default_weights[skill.lower()] = clamped_weight

            logger.info(
                f"Loaded {len(self._default_weights)} default skill weights from "
                f"{self.default_weights_path}"
            )

        except Exception as e:
            logger.error(
                f"Unexpected error processing default weights from "
                f"{self.default_weights_path}: {e}. Using fallback weights."
            )

    def analyze_job_description(
        self, text: str, skills: List[str]
    ) -> Dict[str, float]:
        """
        Analyze job description text and assign importance weights to skills.

        Args:
            text: The job description text
            skills: List of skills to analyze

        Returns:
            Dictionary mapping skill names to importance weights (0.0-1.0)
        """
        if not text or not isinstance(text, str):
            logger.warning("Invalid job description text provided")
            return self.get_default_weights(skills)

        if not skills or not isinstance(skills, list):
            logger.warning("Invalid skills list provided")
            return {}

        # Track processing time for performance monitoring
        import time
        start_time = time.time()

        skill_weights = {}
        critical_skills = []
        preferred_skills = []
        default_skills = []

        for skill in skills:
            if not isinstance(skill, str) or not skill.strip():
                continue

            # Detect importance from context
            weight = self.detect_importance_indicators(text, skill)

            skill_weights[skill] = weight

            # Categorize skills for logging
            if weight > 0.7:
                critical_skills.append(skill)
            elif weight < 0.5:
                preferred_skills.append(skill)
            else:
                default_skills.append(skill)

        elapsed_time = time.time() - start_time

        # Log importance weight assignments
        logger.info(
            f"Importance weight analysis completed in {elapsed_time:.3f}s. "
            f"Analyzed {len(skill_weights)} skills: "
            f"{len(critical_skills)} critical (>0.7), "
            f"{len(default_skills)} standard (0.5-0.7), "
            f"{len(preferred_skills)} preferred (<0.5)"
        )

        # Log detailed weight assignments for critical skills
        if critical_skills:
            logger.info(
                f"Critical skills detected: {', '.join([f'{s} ({skill_weights[s]:.2f})' for s in critical_skills])}"
            )

        if preferred_skills:
            logger.debug(
                f"Preferred skills detected: {', '.join([f'{s} ({skill_weights[s]:.2f})' for s in preferred_skills])}"
            )

        return skill_weights

    def detect_importance_indicators(self, text: str, skill: str) -> float:
        """
        Detect importance indicators in the context around a skill mention.

        Args:
            text: The job description text
            skill: The skill to analyze

        Returns:
            Importance weight (0.0-1.0) based on detected indicators
        """
        if not text or not skill:
            return self.DEFAULT_WEIGHT

        # Normalize text for case-insensitive search
        text_lower = text.lower()
        skill_lower = skill.lower()

        # Find all occurrences of the skill in the text
        skill_pattern = re.compile(
            r'\b' + re.escape(skill_lower) + r'\b', re.IGNORECASE)
        matches = list(skill_pattern.finditer(text_lower))

        if not matches:
            # Skill not found in text, use default weight from config or fallback
            return self._default_weights.get(skill_lower, self.DEFAULT_WEIGHT)

        # Track the highest weight found across all mentions
        max_weight = 0.0

        for match in matches:
            # Extract context around the skill mention
            start_pos = max(0, match.start() - self.CONTEXT_WINDOW)
            end_pos = min(len(text_lower), match.end() + self.CONTEXT_WINDOW)
            context = text_lower[start_pos:end_pos]

            # Find the closest indicator to the skill mention
            # Track distance and weight for each indicator found
            closest_distance = float('inf')
            closest_weight = 0.0

            # Check for preferred indicators
            for pattern in self._preferred_patterns:
                for indicator_match in pattern.finditer(context):
                    # Calculate distance from skill mention (relative to context)
                    skill_pos_in_context = match.start() - start_pos
                    distance = abs(indicator_match.start() -
                                   skill_pos_in_context)

                    if distance < closest_distance:
                        closest_distance = distance
                        closest_weight = 0.4

            # Check for critical indicators (higher priority if same distance)
            for pattern in self._critical_patterns:
                for indicator_match in pattern.finditer(context):
                    # Check for negation patterns near the critical indicator
                    negation_pattern = re.compile(
                        r'\b(not|no|isn\'t|aren\'t|without)\s+' +
                        pattern.pattern,
                        re.IGNORECASE
                    )
                    if negation_pattern.search(context):
                        continue  # Skip negated indicators

                    # Calculate distance from skill mention (relative to context)
                    skill_pos_in_context = match.start() - start_pos
                    distance = abs(indicator_match.start() -
                                   skill_pos_in_context)

                    # Use critical indicator if it's closer or same distance as preferred
                    if distance <= closest_distance:
                        closest_distance = distance
                        closest_weight = 0.9

            # Update max weight if we found an indicator
            if closest_weight > 0:
                max_weight = max(max_weight, closest_weight)

        # If no indicators found, use default weight
        if max_weight == 0.0:
            return self._default_weights.get(skill_lower, self.DEFAULT_WEIGHT)

        return max_weight

    def get_default_weights(self, skills: List[str]) -> Dict[str, float]:
        """
        Get default importance weights for a list of skills.

        Args:
            skills: List of skill names

        Returns:
            Dictionary mapping skill names to default weights
        """
        if not skills or not isinstance(skills, list):
            return {}

        weights = {}
        for skill in skills:
            if not isinstance(skill, str) or not skill.strip():
                continue

            skill_lower = skill.lower()
            weights[skill] = self._default_weights.get(
                skill_lower, self.DEFAULT_WEIGHT
            )

        return weights
