"""
Configuration Validator Module

This module provides JSON schema validation for configuration files
used by the Resume Screening AI system.
"""

import json
import logging
from typing import Dict, Any, List, Tuple, Optional


logger = logging.getLogger(__name__)


class ConfigValidator:
    """
    Validates configuration files against predefined JSON schemas.
    """

    # Schema for synonyms.json
    SYNONYMS_SCHEMA = {
        "type": "object",
        "required": ["synonym_groups"],
        "properties": {
            "synonym_groups": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["primary", "synonyms"],
                    "properties": {
                        "primary": {
                            "type": "string",
                            "minLength": 1
                        },
                        "synonyms": {
                            "type": "array",
                            "items": {
                                "type": "string",
                                "minLength": 1
                            }
                        }
                    },
                    "additionalProperties": False
                }
            }
        }
    }

    # Schema for default_weights.json
    WEIGHTS_SCHEMA = {
        "type": "object",
        "required": ["skill_weights"],
        "properties": {
            "skill_weights": {
                "type": "object",
                "patternProperties": {
                    "^[^_].*": {  # Keys not starting with underscore (comments)
                        "type": "number",
                        "minimum": 0.0,
                        "maximum": 1.0
                    },
                    "^_.*": {  # Allow comment keys starting with underscore
                        "type": "string"
                    }
                },
                "additionalProperties": True
            },
            "_documentation": {
                "type": "object"
            }
        },
        "additionalProperties": True
    }

    @staticmethod
    def validate_synonyms(data: Any) -> Tuple[bool, List[str]]:
        """
        Validate synonym configuration data against schema.

        Args:
            data: The parsed JSON data to validate

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Check root structure
        if not isinstance(data, dict):
            errors.append("Root element must be an object/dictionary")
            return False, errors

        if "synonym_groups" not in data:
            errors.append("Missing required field: 'synonym_groups'")
            return False, errors

        synonym_groups = data["synonym_groups"]

        if not isinstance(synonym_groups, list):
            errors.append("Field 'synonym_groups' must be an array")
            return False, errors

        # Validate each synonym group
        for idx, group in enumerate(synonym_groups):
            if not isinstance(group, dict):
                errors.append(
                    f"Synonym group at index {idx} must be an object")
                continue

            # Check required fields
            if "primary" not in group:
                errors.append(
                    f"Synonym group at index {idx} missing required field: 'primary'")
                continue

            if "synonyms" not in group:
                errors.append(
                    f"Synonym group at index {idx} missing required field: 'synonyms'")
                continue

            # Validate primary field
            primary = group["primary"]
            if not isinstance(primary, str):
                errors.append(
                    f"Synonym group at index {idx}: 'primary' must be a string")
            elif not primary.strip():
                errors.append(
                    f"Synonym group at index {idx}: 'primary' cannot be empty")

            # Validate synonyms field
            synonyms = group["synonyms"]
            if not isinstance(synonyms, list):
                errors.append(
                    f"Synonym group at index {idx}: 'synonyms' must be an array")
            else:
                for syn_idx, synonym in enumerate(synonyms):
                    if not isinstance(synonym, str):
                        errors.append(
                            f"Synonym group at index {idx}, synonym at index {syn_idx}: "
                            "must be a string"
                        )
                    elif not synonym.strip():
                        errors.append(
                            f"Synonym group at index {idx}, synonym at index {syn_idx}: "
                            "cannot be empty"
                        )

            # Check for unexpected fields
            allowed_fields = {"primary", "synonyms"}
            extra_fields = set(group.keys()) - allowed_fields
            if extra_fields:
                errors.append(
                    f"Synonym group at index {idx} has unexpected fields: {extra_fields}"
                )

        is_valid = len(errors) == 0
        return is_valid, errors

    @staticmethod
    def validate_weights(data: Any) -> Tuple[bool, List[str]]:
        """
        Validate default weights configuration data against schema.

        Args:
            data: The parsed JSON data to validate

        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []

        # Check root structure
        if not isinstance(data, dict):
            errors.append("Root element must be an object/dictionary")
            return False, errors

        if "skill_weights" not in data:
            errors.append("Missing required field: 'skill_weights'")
            return False, errors

        skill_weights = data["skill_weights"]

        if not isinstance(skill_weights, dict):
            errors.append("Field 'skill_weights' must be an object/dictionary")
            return False, errors

        # Validate each skill weight
        for skill, weight in skill_weights.items():
            # Skip comment fields (starting with underscore)
            if skill.startswith("_"):
                if not isinstance(weight, str):
                    errors.append(
                        f"Comment field '{skill}' should have a string value, got {type(weight).__name__}"
                    )
                continue

            # Validate weight value
            if not isinstance(weight, (int, float)):
                errors.append(
                    f"Skill '{skill}': weight must be a number, got {type(weight).__name__}"
                )
                continue

            # Check weight range
            if weight < 0.0 or weight > 1.0:
                errors.append(
                    f"Skill '{skill}': weight must be between 0.0 and 1.0, got {weight}"
                )

        is_valid = len(errors) == 0
        return is_valid, errors

    @staticmethod
    def validate_json_file(
        file_path: str,
        validator_func: callable
    ) -> Tuple[bool, Optional[Dict], List[str]]:
        """
        Load and validate a JSON configuration file.

        Args:
            file_path: Path to the JSON file
            validator_func: Validation function to use (validate_synonyms or validate_weights)

        Returns:
            Tuple of (is_valid, parsed_data, error_messages)
        """
        errors = []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except FileNotFoundError:
            errors.append(f"Configuration file not found: {file_path}")
            return False, None, errors
        except json.JSONDecodeError as e:
            errors.append(f"Invalid JSON syntax in {file_path}: {e}")
            return False, None, errors
        except Exception as e:
            errors.append(f"Error reading {file_path}: {e}")
            return False, None, errors

        # Validate the data
        is_valid, validation_errors = validator_func(data)
        errors.extend(validation_errors)

        return is_valid, data, errors

    @staticmethod
    def log_validation_errors(file_path: str, errors: List[str]) -> None:
        """
        Log validation errors with helpful messages.

        Args:
            file_path: Path to the configuration file
            errors: List of error messages
        """
        if not errors:
            return

        logger.error(f"Configuration validation failed for {file_path}:")
        for error in errors:
            logger.error(f"  - {error}")

        logger.error(
            f"Please fix the errors in {file_path} or the system will use "
            "fallback behavior (empty mappings/default weights)."
        )
