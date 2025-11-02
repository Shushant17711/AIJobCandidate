"""
Skill Normalizer Module

This module provides functionality to normalize skill variations to their canonical forms.
For example, "JS" -> "JavaScript", "py" -> "Python", etc.
"""

import json
import os
from typing import Dict, List, Set


class SkillNormalizer:
    """
    Normalizes skill variations to canonical skill names.

    Loads a skills database from JSON and creates a mapping from all variations
    (including the canonical form) to the canonical skill name.
    """

    def __init__(self, skills_db_path: str = None):
        """
        Initialize the SkillNormalizer with a skills database.

        Args:
            skills_db_path: Path to the skills.json file. If None, uses default path.
        """
        if skills_db_path is None:
            # Default to data/skills.json relative to project root
            current_dir = os.path.dirname(os.path.abspath(__file__))
            project_root = os.path.dirname(current_dir)
            skills_db_path = os.path.join(project_root, 'data', 'skills.json')

        self.skills_db_path = skills_db_path
        self.variation_to_canonical: Dict[str, str] = {}
        self.canonical_skills: Set[str] = set()
        self._load_skills_database()

    def _load_skills_database(self):
        """
        Load the skills database and build the variation-to-canonical mapping.
        """
        try:
            with open(self.skills_db_path, 'r', encoding='utf-8') as f:
                skills_data = json.load(f)

            # Process each category in the skills database
            for category, skills in skills_data.items():
                for canonical_name, variations in skills.items():
                    # Add canonical name to the set
                    self.canonical_skills.add(canonical_name)

                    # Map canonical name to itself (lowercase)
                    canonical_lower = canonical_name.lower()
                    self.variation_to_canonical[canonical_lower] = canonical_name

                    # Map all variations to the canonical name
                    for variation in variations:
                        variation_lower = variation.lower()
                        self.variation_to_canonical[variation_lower] = canonical_name

        except FileNotFoundError:
            raise FileNotFoundError(
                f"Skills database not found at: {self.skills_db_path}")
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in skills database: {e}")

    def normalize(self, skill: str) -> str:
        """
        Normalize a skill variation to its canonical form.

        Args:
            skill: The skill name or variation to normalize

        Returns:
            The canonical skill name if found, otherwise the original skill (title-cased)
        """
        skill_lower = skill.lower().strip()

        # Return canonical form if found in mapping
        if skill_lower in self.variation_to_canonical:
            return self.variation_to_canonical[skill_lower]

        # If not found, return the original skill with title case
        return skill.strip().title()

    def normalize_list(self, skills: List[str]) -> List[str]:
        """
        Normalize a list of skills to their canonical forms.

        Args:
            skills: List of skill names or variations

        Returns:
            List of normalized canonical skill names (duplicates removed)
        """
        normalized = [self.normalize(skill) for skill in skills]
        # Remove duplicates while preserving order
        seen = set()
        result = []
        for skill in normalized:
            if skill not in seen:
                seen.add(skill)
                result.append(skill)
        return result

    def is_known_skill(self, skill: str) -> bool:
        """
        Check if a skill is in the skills database.

        Args:
            skill: The skill name to check

        Returns:
            True if the skill (or its variation) is in the database, False otherwise
        """
        skill_lower = skill.lower().strip()
        return skill_lower in self.variation_to_canonical

    def get_all_canonical_skills(self) -> List[str]:
        """
        Get all canonical skill names from the database.

        Returns:
            List of all canonical skill names
        """
        return sorted(list(self.canonical_skills))

    def get_variations(self, canonical_skill: str) -> List[str]:
        """
        Get all variations for a canonical skill name.

        Args:
            canonical_skill: The canonical skill name

        Returns:
            List of all variations (including the canonical form) for the skill
        """
        variations = [
            var for var, canon in self.variation_to_canonical.items()
            if canon == canonical_skill
        ]
        return variations
