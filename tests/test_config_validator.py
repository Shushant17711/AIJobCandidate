"""
Unit tests for the ConfigValidator module.
"""

import pytest
import json
import tempfile
import os
from src.config_validator import ConfigValidator


class TestConfigValidator:
    """Test suite for ConfigValidator class."""

    # Tests for validate_synonyms

    def test_validate_synonyms_valid_data(self):
        """Test validation of valid synonym data."""
        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", "ECMAScript"]
                },
                {
                    "primary": "Python",
                    "synonyms": ["Py"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_synonyms_invalid_root_type(self):
        """Test validation with non-dict root."""
        data = []

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("Root element must be an object" in err for err in errors)

    def test_validate_synonyms_missing_synonym_groups(self):
        """Test validation with missing synonym_groups field."""
        data = {"other_field": []}

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any(
            "Missing required field: 'synonym_groups'" in err for err in errors)

    def test_validate_synonyms_non_array_synonym_groups(self):
        """Test validation with non-array synonym_groups."""
        data = {"synonym_groups": "not_an_array"}

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("'synonym_groups' must be an array" in err for err in errors)

    def test_validate_synonyms_missing_primary(self):
        """Test validation with missing primary field."""
        data = {
            "synonym_groups": [
                {
                    "synonyms": ["JS"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("missing required field: 'primary'" in err for err in errors)

    def test_validate_synonyms_missing_synonyms(self):
        """Test validation with missing synonyms field."""
        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript"
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("missing required field: 'synonyms'" in err for err in errors)

    def test_validate_synonyms_non_string_primary(self):
        """Test validation with non-string primary."""
        data = {
            "synonym_groups": [
                {
                    "primary": 123,
                    "synonyms": ["JS"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("'primary' must be a string" in err for err in errors)

    def test_validate_synonyms_empty_primary(self):
        """Test validation with empty primary string."""
        data = {
            "synonym_groups": [
                {
                    "primary": "",
                    "synonyms": ["JS"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("'primary' cannot be empty" in err for err in errors)

    def test_validate_synonyms_non_array_synonyms(self):
        """Test validation with non-array synonyms."""
        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": "JS"
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("'synonyms' must be an array" in err for err in errors)

    def test_validate_synonyms_non_string_synonym_item(self):
        """Test validation with non-string synonym items."""
        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", 123, "ES6"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("must be a string" in err for err in errors)

    def test_validate_synonyms_empty_synonym_item(self):
        """Test validation with empty synonym strings."""
        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", "", "ES6"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("cannot be empty" in err for err in errors)

    def test_validate_synonyms_unexpected_fields(self):
        """Test validation with unexpected fields."""
        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS"],
                    "extra_field": "value"
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("unexpected fields" in err for err in errors)

    def test_validate_synonyms_multiple_errors(self):
        """Test validation with multiple errors."""
        data = {
            "synonym_groups": [
                {
                    "primary": "",
                    "synonyms": "not_array"
                },
                {
                    "synonyms": ["JS"]
                }
            ]
        }

        is_valid, errors = ConfigValidator.validate_synonyms(data)

        assert is_valid is False
        assert len(errors) >= 3  # Multiple errors should be reported

    # Tests for validate_weights

    def test_validate_weights_valid_data(self):
        """Test validation of valid weights data."""
        data = {
            "skill_weights": {
                "Python": 0.7,
                "JavaScript": 0.6,
                "AWS": 0.8
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_weights_with_comments(self):
        """Test validation with comment fields."""
        data = {
            "skill_weights": {
                "_comment": "This is a comment",
                "Python": 0.7,
                "_note": "Another comment",
                "JavaScript": 0.6
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_weights_with_documentation(self):
        """Test validation with _documentation field."""
        data = {
            "_documentation": {
                "description": "Default weights"
            },
            "skill_weights": {
                "Python": 0.7
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_weights_invalid_root_type(self):
        """Test validation with non-dict root."""
        data = []

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("Root element must be an object" in err for err in errors)

    def test_validate_weights_missing_skill_weights(self):
        """Test validation with missing skill_weights field."""
        data = {"other_field": {}}

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any(
            "Missing required field: 'skill_weights'" in err for err in errors)

    def test_validate_weights_non_dict_skill_weights(self):
        """Test validation with non-dict skill_weights."""
        data = {"skill_weights": []}

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("'skill_weights' must be an object" in err for err in errors)

    def test_validate_weights_non_numeric_weight(self):
        """Test validation with non-numeric weight value."""
        data = {
            "skill_weights": {
                "Python": "high"
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("weight must be a number" in err for err in errors)

    def test_validate_weights_out_of_range_high(self):
        """Test validation with weight above 1.0."""
        data = {
            "skill_weights": {
                "Python": 1.5
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("must be between 0.0 and 1.0" in err for err in errors)

    def test_validate_weights_out_of_range_low(self):
        """Test validation with weight below 0.0."""
        data = {
            "skill_weights": {
                "Python": -0.3
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("must be between 0.0 and 1.0" in err for err in errors)

    def test_validate_weights_boundary_values(self):
        """Test validation with boundary values (0.0 and 1.0)."""
        data = {
            "skill_weights": {
                "MinSkill": 0.0,
                "MaxSkill": 1.0
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is True
        assert len(errors) == 0

    def test_validate_weights_comment_with_non_string_value(self):
        """Test validation with comment field having non-string value."""
        data = {
            "skill_weights": {
                "_comment": 123,
                "Python": 0.7
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) > 0
        assert any("should have a string value" in err for err in errors)

    def test_validate_weights_multiple_errors(self):
        """Test validation with multiple errors."""
        data = {
            "skill_weights": {
                "Python": 1.5,
                "JavaScript": -0.2,
                "Java": "high"
            }
        }

        is_valid, errors = ConfigValidator.validate_weights(data)

        assert is_valid is False
        assert len(errors) >= 3  # Multiple errors should be reported

    # Tests for validate_json_file

    def test_validate_json_file_synonyms_valid(self):
        """Test validating a valid synonyms JSON file."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS"]
                }
            ]
        }

        json.dump(data, temp_file)
        temp_file.close()

        try:
            is_valid, parsed_data, errors = ConfigValidator.validate_json_file(
                temp_file.name,
                ConfigValidator.validate_synonyms
            )

            assert is_valid is True
            assert parsed_data is not None
            assert len(errors) == 0
        finally:
            os.unlink(temp_file.name)

    def test_validate_json_file_weights_valid(self):
        """Test validating a valid weights JSON file."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        data = {
            "skill_weights": {
                "Python": 0.7
            }
        }

        json.dump(data, temp_file)
        temp_file.close()

        try:
            is_valid, parsed_data, errors = ConfigValidator.validate_json_file(
                temp_file.name,
                ConfigValidator.validate_weights
            )

            assert is_valid is True
            assert parsed_data is not None
            assert len(errors) == 0
        finally:
            os.unlink(temp_file.name)

    def test_validate_json_file_not_found(self):
        """Test validating a non-existent file."""
        is_valid, parsed_data, errors = ConfigValidator.validate_json_file(
            "nonexistent.json",
            ConfigValidator.validate_synonyms
        )

        assert is_valid is False
        assert parsed_data is None
        assert len(errors) > 0
        assert any("not found" in err for err in errors)

    def test_validate_json_file_invalid_json(self):
        """Test validating a file with invalid JSON."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        temp_file.write("{ invalid json }")
        temp_file.close()

        try:
            is_valid, parsed_data, errors = ConfigValidator.validate_json_file(
                temp_file.name,
                ConfigValidator.validate_synonyms
            )

            assert is_valid is False
            assert parsed_data is None
            assert len(errors) > 0
            assert any("Invalid JSON syntax" in err for err in errors)
        finally:
            os.unlink(temp_file.name)

    def test_validate_json_file_invalid_structure(self):
        """Test validating a file with valid JSON but invalid structure."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        data = {"invalid_field": []}
        json.dump(data, temp_file)
        temp_file.close()

        try:
            is_valid, parsed_data, errors = ConfigValidator.validate_json_file(
                temp_file.name,
                ConfigValidator.validate_synonyms
            )

            assert is_valid is False
            assert parsed_data is not None  # JSON was parsed
            assert len(errors) > 0  # But validation failed
        finally:
            os.unlink(temp_file.name)

    # Tests for log_validation_errors

    def test_log_validation_errors_with_errors(self, caplog):
        """Test logging validation errors."""
        import logging
        caplog.set_level(logging.ERROR)

        errors = [
            "Error 1: Missing field",
            "Error 2: Invalid type"
        ]

        ConfigValidator.log_validation_errors("test.json", errors)

        # Check that errors were logged
        assert "Configuration validation failed for test.json" in caplog.text
        assert "Error 1: Missing field" in caplog.text
        assert "Error 2: Invalid type" in caplog.text

    def test_log_validation_errors_no_errors(self, caplog):
        """Test logging with no errors."""
        import logging
        caplog.set_level(logging.ERROR)

        ConfigValidator.log_validation_errors("test.json", [])

        # Should not log anything
        assert "Configuration validation failed" not in caplog.text
