"""
Unit tests for the SynonymManager module.
"""

import pytest
import json
import tempfile
import os
from pathlib import Path
from src.synonym_manager import SynonymManager


class TestSynonymManager:
    """Test suite for SynonymManager class."""

    @pytest.fixture
    def temp_synonyms_file(self):
        """Create a temporary synonyms JSON file for testing."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", "ECMAScript", "ES6", "Node.js"]
                },
                {
                    "primary": "Python",
                    "synonyms": ["Py", "Python3"]
                },
                {
                    "primary": "Kubernetes",
                    "synonyms": ["K8s", "K8", "Container Orchestration"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        yield temp_file.name

        # Cleanup
        os.unlink(temp_file.name)

    @pytest.fixture
    def manager_with_data(self, temp_synonyms_file):
        """Create a SynonymManager instance with test data."""
        return SynonymManager(synonyms_db_path=temp_synonyms_file)

    def test_initialization_with_valid_file(self, temp_synonyms_file):
        """Test SynonymManager initialization with a valid synonyms file."""
        manager = SynonymManager(synonyms_db_path=temp_synonyms_file)

        # Verify that synonyms were loaded
        assert manager.get_primary_skill("JS") == "javascript"
        assert manager.get_primary_skill("Python") == "python"

    def test_initialization_with_missing_file(self):
        """Test SynonymManager initialization with a non-existent file."""
        manager = SynonymManager(synonyms_db_path="nonexistent.json")

        # Should not raise an error, just log a warning
        # Verify empty mappings
        assert manager.get_primary_skill("JavaScript") == "javascript"
        assert manager.get_all_synonyms("JavaScript") == []

    def test_initialization_with_default_path(self):
        """Test SynonymManager initialization with default path."""
        manager = SynonymManager()

        # Should use default path data/synonyms.json
        assert manager.synonyms_db_path.replace("\\", "/").endswith("data/synonyms.json")

    def test_get_primary_skill_exact_match(self, manager_with_data):
        """Test getting primary skill with exact primary name."""
        assert manager_with_data.get_primary_skill(
            "JavaScript") == "javascript"
        assert manager_with_data.get_primary_skill("Python") == "python"

    def test_get_primary_skill_synonym_match(self, manager_with_data):
        """Test getting primary skill with synonym."""
        assert manager_with_data.get_primary_skill("JS") == "javascript"
        assert manager_with_data.get_primary_skill("ES6") == "javascript"
        assert manager_with_data.get_primary_skill("Py") == "python"
        assert manager_with_data.get_primary_skill("K8s") == "kubernetes"

    def test_get_primary_skill_case_insensitive(self, manager_with_data):
        """Test that primary skill lookup is case-insensitive."""
        assert manager_with_data.get_primary_skill(
            "javascript") == "javascript"
        assert manager_with_data.get_primary_skill(
            "JAVASCRIPT") == "javascript"
        assert manager_with_data.get_primary_skill(
            "JaVaScRiPt") == "javascript"
        assert manager_with_data.get_primary_skill("js") == "javascript"
        assert manager_with_data.get_primary_skill("JS") == "javascript"

    def test_get_primary_skill_unknown_skill(self, manager_with_data):
        """Test getting primary skill for unknown skill."""
        result = manager_with_data.get_primary_skill("UnknownSkill")
        assert result == "unknownskill"

    def test_get_primary_skill_empty_string(self, manager_with_data):
        """Test getting primary skill with empty string."""
        assert manager_with_data.get_primary_skill("") == ""

    def test_get_primary_skill_none(self, manager_with_data):
        """Test getting primary skill with None."""
        assert manager_with_data.get_primary_skill(None) == ""

    def test_get_all_synonyms_for_primary(self, manager_with_data):
        """Test getting all synonyms for a primary skill."""
        synonyms = manager_with_data.get_all_synonyms("JavaScript")

        # Should include primary and all synonyms
        assert "javascript" in synonyms
        assert "js" in synonyms
        assert "ecmascript" in synonyms
        assert "es6" in synonyms
        assert "node.js" in synonyms
        assert len(synonyms) == 5

    def test_get_all_synonyms_for_synonym(self, manager_with_data):
        """Test getting all synonyms when querying with a synonym."""
        synonyms = manager_with_data.get_all_synonyms("JS")

        # Should return the same set as querying with primary
        assert "javascript" in synonyms
        assert "js" in synonyms
        assert "ecmascript" in synonyms
        assert "es6" in synonyms
        assert "node.js" in synonyms

    def test_get_all_synonyms_unknown_skill(self, manager_with_data):
        """Test getting all synonyms for unknown skill."""
        synonyms = manager_with_data.get_all_synonyms("UnknownSkill")
        assert synonyms == []

    def test_get_all_synonyms_empty_string(self, manager_with_data):
        """Test getting all synonyms with empty string."""
        assert manager_with_data.get_all_synonyms("") == []

    def test_get_all_synonyms_none(self, manager_with_data):
        """Test getting all synonyms with None."""
        assert manager_with_data.get_all_synonyms(None) == []

    def test_are_synonyms_same_primary(self, manager_with_data):
        """Test that primary and its synonyms are recognized as synonyms."""
        assert manager_with_data.are_synonyms("JavaScript", "JS") is True
        assert manager_with_data.are_synonyms("JavaScript", "ES6") is True
        assert manager_with_data.are_synonyms("JS", "ECMAScript") is True

    def test_are_synonyms_bidirectional(self, manager_with_data):
        """Test that synonym relationship is bidirectional."""
        assert manager_with_data.are_synonyms("JS", "JavaScript") is True
        assert manager_with_data.are_synonyms("JavaScript", "JS") is True
        assert manager_with_data.are_synonyms("K8s", "Kubernetes") is True
        assert manager_with_data.are_synonyms("Kubernetes", "K8s") is True

    def test_are_synonyms_different_skills(self, manager_with_data):
        """Test that different skills are not synonyms."""
        assert manager_with_data.are_synonyms("JavaScript", "Python") is False
        assert manager_with_data.are_synonyms("JS", "Py") is False
        assert manager_with_data.are_synonyms("Kubernetes", "Python") is False

    def test_are_synonyms_case_insensitive(self, manager_with_data):
        """Test that synonym checking is case-insensitive."""
        assert manager_with_data.are_synonyms("javascript", "js") is True
        assert manager_with_data.are_synonyms("JAVASCRIPT", "JS") is True
        assert manager_with_data.are_synonyms("JaVaScRiPt", "Js") is True

    def test_are_synonyms_unknown_skills(self, manager_with_data):
        """Test synonym checking with unknown skills."""
        assert manager_with_data.are_synonyms("Unknown1", "Unknown2") is False
        assert manager_with_data.are_synonyms("JavaScript", "Unknown") is False

    def test_are_synonyms_empty_strings(self, manager_with_data):
        """Test synonym checking with empty strings."""
        assert manager_with_data.are_synonyms("", "") is False
        assert manager_with_data.are_synonyms("JavaScript", "") is False

    def test_are_synonyms_none_values(self, manager_with_data):
        """Test synonym checking with None values."""
        assert manager_with_data.are_synonyms(None, None) is False
        assert manager_with_data.are_synonyms("JavaScript", None) is False

    def test_add_synonym_group_new_group(self, manager_with_data):
        """Test adding a new synonym group."""
        manager_with_data.add_synonym_group("Ruby", ["rb", "Ruby on Rails"])

        # Verify the new group was added
        assert manager_with_data.get_primary_skill("Ruby") == "ruby"
        assert manager_with_data.get_primary_skill("rb") == "ruby"
        assert manager_with_data.are_synonyms("Ruby", "rb") is True

    def test_add_synonym_group_update_existing(self, manager_with_data):
        """Test updating an existing synonym group."""
        # Add new synonyms to JavaScript
        manager_with_data.add_synonym_group(
            "JavaScript",
            ["JS", "ECMAScript", "ES6", "ES2020", "TypeScript"]
        )

        # Verify the group was updated
        synonyms = manager_with_data.get_all_synonyms("JavaScript")
        assert "es2020" in synonyms
        assert "typescript" in synonyms

    def test_add_synonym_group_invalid_primary(self, manager_with_data):
        """Test adding synonym group with invalid primary."""
        with pytest.raises(ValueError):
            manager_with_data.add_synonym_group("", ["synonym1"])

        with pytest.raises(ValueError):
            manager_with_data.add_synonym_group(None, ["synonym1"])

    def test_add_synonym_group_invalid_synonyms(self, manager_with_data):
        """Test adding synonym group with invalid synonyms list."""
        with pytest.raises(ValueError):
            manager_with_data.add_synonym_group("NewSkill", "not_a_list")

        with pytest.raises(ValueError):
            manager_with_data.add_synonym_group("NewSkill", None)

    def test_add_synonym_group_empty_synonyms_list(self, manager_with_data):
        """Test adding synonym group with empty synonyms list."""
        # Should work, just creates a group with only the primary
        manager_with_data.add_synonym_group("NewSkill", [])

        synonyms = manager_with_data.get_all_synonyms("NewSkill")
        assert synonyms == ["newskill"]

    def test_reload_synonyms(self, temp_synonyms_file):
        """Test reloading synonyms from file."""
        manager = SynonymManager(synonyms_db_path=temp_synonyms_file)

        # Verify initial state
        assert manager.are_synonyms("JavaScript", "JS") is True

        # Modify the file
        new_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", "ECMAScript", "ES6", "ES2021"]
                },
                {
                    "primary": "Go",
                    "synonyms": ["Golang"]
                }
            ]
        }

        with open(temp_synonyms_file, 'w') as f:
            json.dump(new_data, f)

        # Reload
        manager.reload_synonyms()

        # Verify new data is loaded
        assert manager.are_synonyms("Go", "Golang") is True
        synonyms = manager.get_all_synonyms("JavaScript")
        assert "es2021" in synonyms

    def test_reload_synonyms_with_invalid_json(self, temp_synonyms_file):
        """Test reloading synonyms with invalid JSON."""
        manager = SynonymManager(synonyms_db_path=temp_synonyms_file)

        # Verify initial state
        initial_synonyms = manager.get_all_synonyms("JavaScript")
        assert len(initial_synonyms) > 0

        # Write invalid JSON
        with open(temp_synonyms_file, 'w') as f:
            f.write("{ invalid json }")

        # Reload should handle error gracefully
        manager.reload_synonyms()

        # Mappings should be cleared
        assert manager.get_all_synonyms("JavaScript") == []

    def test_reload_synonyms_with_missing_file(self):
        """Test reloading synonyms when file is deleted."""
        # Create a temp file and then delete it
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )
        temp_path = temp_file.name
        temp_file.close()

        # Create manager with the file
        manager = SynonymManager(synonyms_db_path=temp_path)

        # Delete the file
        if os.path.exists(temp_path):
            os.unlink(temp_path)

        # Reload should handle missing file gracefully
        manager.reload_synonyms()

        # Mappings should be cleared
        assert manager.get_all_synonyms("JavaScript") == []

    def test_invalid_json_structure_missing_synonym_groups(self):
        """Test handling of JSON file with missing synonym_groups key."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid structure
        json.dump({"invalid_key": []}, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_invalid_json_structure_non_list_synonym_groups(self):
        """Test handling of JSON file with non-list synonym_groups."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid structure
        json.dump({"synonym_groups": "not_a_list"}, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_circular_reference_handling(self):
        """Test handling of circular references in synonym groups."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Create data with potential circular reference
        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS"]
                },
                {
                    "primary": "JS",
                    "synonyms": ["JavaScript"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle circular reference (last one wins)
            # Both should map to the same primary
            primary1 = manager.get_primary_skill("JavaScript")
            primary2 = manager.get_primary_skill("JS")
            assert primary1 == primary2
        finally:
            os.unlink(temp_file.name)

    def test_synonym_group_with_empty_synonyms(self):
        """Test handling of synonym group with empty synonym strings."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", "", "  ", "ES6"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # With strict validation, empty synonyms cause validation failure
            # Should result in empty mappings
            synonyms = manager.get_all_synonyms("JavaScript")
            assert synonyms == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_invalid_root_structure(self):
        """Test validation with invalid root structure (not an object)."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid structure (array instead of object)
        json.dump([], temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_missing_primary_field(self):
        """Test validation with synonym group missing primary field."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "synonyms": ["JS", "ECMAScript"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_missing_synonyms_field(self):
        """Test validation with synonym group missing synonyms field."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript"
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_empty_primary_string(self):
        """Test validation with empty primary string."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "",
                    "synonyms": ["JS"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_non_string_primary(self):
        """Test validation with non-string primary field."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": 123,
                    "synonyms": ["JS"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_non_array_synonyms(self):
        """Test validation with non-array synonyms field."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": "JS"
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_non_string_synonym_items(self):
        """Test validation with non-string items in synonyms array."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS", 123, None, "ES6"]
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_unexpected_fields(self):
        """Test validation with unexpected fields in synonym group."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        synonyms_data = {
            "synonym_groups": [
                {
                    "primary": "JavaScript",
                    "synonyms": ["JS"],
                    "unexpected_field": "value"
                }
            ]
        }

        json.dump(synonyms_data, temp_file)
        temp_file.close()

        try:
            manager = SynonymManager(synonyms_db_path=temp_file.name)

            # Should handle gracefully with empty mappings due to validation error
            assert manager.get_all_synonyms("JavaScript") == []
        finally:
            os.unlink(temp_file.name)

    def test_validation_valid_configuration(self, temp_synonyms_file):
        """Test that valid configuration passes validation."""
        manager = SynonymManager(synonyms_db_path=temp_synonyms_file)

        # Should load successfully
        assert manager.are_synonyms("JavaScript", "JS") is True
        assert manager.are_synonyms("Python", "Py") is True
        assert len(manager.get_all_synonyms("JavaScript")) > 0
