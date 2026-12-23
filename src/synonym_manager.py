"""
Synonym Manager Module

This module provides functionality for managing skill synonym relationships
and performing bidirectional synonym lookups for skill matching.
"""

import json
import logging
from typing import Dict, List, Set, Optional
from pathlib import Path

from src.config_validator import ConfigValidator


logger = logging.getLogger(__name__)


class SynonymManager:
    """
    Manages skill synonym relationships with bidirectional lookup capability.

    Provides O(1) lookup performance for synonym resolution and supports
    hot-reloading of synonym configurations without system restart.
    """

    def __init__(self, synonyms_db_path: Optional[str] = None):
        """
        Initialize the SynonymManager with a synonym database.

        Args:
            synonyms_db_path: Path to the JSON file containing synonym mappings.
                            If None, uses default path 'data/synonyms.json'
        """
        if synonyms_db_path is None:
            synonyms_db_path = str(
                Path(__file__).resolve().parent.parent / "data" / "synonyms.json")

        self.synonyms_db_path = synonyms_db_path

        # Bidirectional mapping: any skill variation -> primary skill
        self._skill_to_primary: Dict[str, str] = {}

        # Mapping: primary skill -> set of all synonyms (including primary)
        self._primary_to_synonyms: Dict[str, Set[str]] = {}

        # Load the synonym database
        self._load_synonyms_database()

    def _load_synonyms_database(self) -> None:
        """
        Load synonym mappings from the JSON configuration file.

        Creates bidirectional mappings for efficient O(1) lookup.
        Handles missing files and invalid JSON gracefully.
        Validates configuration against JSON schema.
        """
        # Reset mappings
        self._skill_to_primary.clear()
        self._primary_to_synonyms.clear()

        # Validate and load the configuration file
        is_valid, data, errors = ConfigValidator.validate_json_file(
            self.synonyms_db_path,
            ConfigValidator.validate_synonyms
        )

        if not is_valid:
            ConfigValidator.log_validation_errors(
                self.synonyms_db_path, errors)
            logger.warning(
                f"Using empty synonym mappings due to validation errors in "
                f"{self.synonyms_db_path}"
            )
            return

        if data is None:
            logger.warning(
                f"Synonym database file not found: {self.synonyms_db_path}. "
                "Starting with empty synonym mappings."
            )
            return

        try:
            synonym_groups = data['synonym_groups']

            # Process each synonym group
            for group in synonym_groups:
                primary = group.get('primary')
                synonyms = group.get('synonyms', [])

                # Normalize to lowercase for case-insensitive matching
                primary_lower = primary.lower()

                # Initialize the synonym set with the primary skill itself
                all_variations = {primary_lower}

                # Add all synonyms
                for synonym in synonyms:
                    if isinstance(synonym, str) and synonym.strip():
                        all_variations.add(synonym.lower())

                # Store in primary_to_synonyms mapping
                self._primary_to_synonyms[primary_lower] = all_variations

                # Create bidirectional mappings
                for variation in all_variations:
                    # Check for circular references or conflicts
                    if variation in self._skill_to_primary:
                        existing_primary = self._skill_to_primary[variation]
                        if existing_primary != primary_lower:
                            logger.warning(
                                f"Skill variation '{variation}' already mapped to "
                                f"'{existing_primary}', now mapping to '{primary_lower}'. "
                                "This may indicate a circular reference or conflict."
                            )

                    self._skill_to_primary[variation] = primary_lower

            logger.info(
                f"Loaded {len(self._primary_to_synonyms)} synonym groups with "
                f"{len(self._skill_to_primary)} total skill variations from "
                f"{self.synonyms_db_path}"
            )

        except Exception as e:
            logger.error(
                f"Unexpected error processing synonym database from "
                f"{self.synonyms_db_path}: {e}. Starting with empty synonym mappings."
            )

    def get_primary_skill(self, skill: str) -> str:
        """
        Get the primary (canonical) skill name for a given skill or synonym.

        Args:
            skill: The skill name or variation to look up

        Returns:
            The primary skill name if found, otherwise returns the input skill
            (normalized to lowercase)
        """
        if not skill or not isinstance(skill, str):
            return skill if skill else ""

        skill_lower = skill.lower()
        return self._skill_to_primary.get(skill_lower, skill_lower)

    def get_all_synonyms(self, skill: str) -> List[str]:
        """
        Get all synonyms (including the primary) for a given skill.

        Args:
            skill: The skill name or variation to look up

        Returns:
            List of all synonyms including the primary skill.
            Returns empty list if skill is not found.
        """
        if not skill or not isinstance(skill, str):
            return []

        # First, resolve to primary skill
        primary = self.get_primary_skill(skill)

        # Get all synonyms for this primary skill
        synonyms_set = self._primary_to_synonyms.get(primary, set())

        return sorted(list(synonyms_set))

    def are_synonyms(self, skill1: str, skill2: str) -> bool:
        """
        Check if two skills are synonyms of each other.

        Args:
            skill1: First skill name
            skill2: Second skill name

        Returns:
            True if the skills are synonyms (map to the same primary skill),
            False otherwise
        """
        if not skill1 or not skill2:
            return False

        if not isinstance(skill1, str) or not isinstance(skill2, str):
            return False

        # Get primary skills for both
        primary1 = self.get_primary_skill(skill1)
        primary2 = self.get_primary_skill(skill2)

        # They are synonyms if they map to the same primary skill
        is_match = primary1 == primary2

        # Log synonym matches for monitoring
        if is_match and skill1.lower() != skill2.lower():
            logger.info(
                f"Synonym match detected: '{skill1}' <-> '{skill2}' "
                f"(primary: '{primary1}')"
            )

        return is_match

    def add_synonym_group(self, primary: str, synonyms: List[str]) -> None:
        """
        Add or update a synonym group.

        Args:
            primary: The primary (canonical) skill name
            synonyms: List of synonym variations for this skill

        Raises:
            ValueError: If primary is empty or synonyms is not a list
        """
        if not primary or not isinstance(primary, str):
            raise ValueError("Primary skill must be a non-empty string")

        if not isinstance(synonyms, list):
            raise ValueError("Synonyms must be a list")

        primary_lower = primary.lower()

        # Create set of all variations (including primary)
        all_variations = {primary_lower}
        for synonym in synonyms:
            if isinstance(synonym, str) and synonym.strip():
                all_variations.add(synonym.lower())

        # Update mappings
        self._primary_to_synonyms[primary_lower] = all_variations

        for variation in all_variations:
            self._skill_to_primary[variation] = primary_lower

        logger.info(
            f"Added/updated synonym group for '{primary}' with "
            f"{len(all_variations)} variations"
        )

    def reload_synonyms(self) -> None:
        """
        Reload synonym mappings from the configuration file.

        Allows hot-reloading of configuration without system restart.
        """
        logger.info(
            f"Configuration reload initiated for synonym database: {self.synonyms_db_path}")

        # Track reload time for performance monitoring
        import time
        start_time = time.time()

        self._load_synonyms_database()

        elapsed_time = time.time() - start_time
        logger.info(
            f"Configuration reload completed in {elapsed_time:.3f}s. "
            f"Loaded {len(self._primary_to_synonyms)} synonym groups with "
            f"{len(self._skill_to_primary)} total variations"
        )
