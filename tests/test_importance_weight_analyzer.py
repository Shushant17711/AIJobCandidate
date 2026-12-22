"""
Unit tests for the ImportanceWeightAnalyzer module.
"""

import pytest
import json
import tempfile
import os
from pathlib import Path
from src.importance_weight_analyzer import ImportanceWeightAnalyzer


class TestImportanceWeightAnalyzer:
    """Test suite for ImportanceWeightAnalyzer class."""

    @pytest.fixture
    def temp_weights_file(self):
        """Create a temporary default weights JSON file for testing."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "Python": 0.7,
                "JavaScript": 0.7,
                "AWS": 0.6,
                "Docker": 0.5,
                "Communication": 0.8
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        yield temp_file.name

        # Cleanup
        os.unlink(temp_file.name)

    @pytest.fixture
    def analyzer_with_defaults(self, temp_weights_file):
        """Create an ImportanceWeightAnalyzer instance with test data."""
        return ImportanceWeightAnalyzer(default_weights_path=temp_weights_file)

    @pytest.fixture
    def analyzer_no_defaults(self):
        """Create an ImportanceWeightAnalyzer instance without default weights."""
        return ImportanceWeightAnalyzer(default_weights_path="nonexistent.json")

    def test_initialization_with_valid_file(self, temp_weights_file):
        """Test ImportanceWeightAnalyzer initialization with valid weights file."""
        analyzer = ImportanceWeightAnalyzer(
            default_weights_path=temp_weights_file)

        # Verify that default weights were loaded
        weights = analyzer.get_default_weights(["Python", "JavaScript"])
        assert weights["Python"] == 0.7
        assert weights["JavaScript"] == 0.7

    def test_initialization_with_missing_file(self):
        """Test ImportanceWeightAnalyzer initialization with non-existent file."""
        analyzer = ImportanceWeightAnalyzer(
            default_weights_path="nonexistent.json")

        # Should not raise an error, just log a warning
        # Verify fallback to DEFAULT_WEIGHT
        weights = analyzer.get_default_weights(["Python"])
        assert weights["Python"] == 0.5

    def test_initialization_with_default_path(self):
        """Test ImportanceWeightAnalyzer initialization with default path."""
        analyzer = ImportanceWeightAnalyzer()

        # Should use default path data/default_weights.json
        assert analyzer.default_weights_path.replace("\\", "/").endswith("data/default_weights.json")

    def test_detect_critical_indicator_required(self, analyzer_no_defaults):
        """Test detection of 'required' as critical indicator."""
        text = "Python is required for this position. Experience with Django is preferred."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Python")

        assert weight == 0.9

    def test_detect_critical_indicator_must_have(self, analyzer_no_defaults):
        """Test detection of 'must have' as critical indicator."""
        text = "Candidates must have experience with JavaScript and React."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "JavaScript")

        assert weight == 0.9

    def test_detect_critical_indicator_essential(self, analyzer_no_defaults):
        """Test detection of 'essential' as critical indicator."""
        text = "AWS experience is essential for cloud infrastructure management."
        weight = analyzer_no_defaults.detect_importance_indicators(text, "AWS")

        assert weight == 0.9

    def test_detect_critical_indicator_critical(self, analyzer_no_defaults):
        """Test detection of 'critical' as critical indicator."""
        text = "Docker knowledge is critical to our DevOps workflow."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Docker")

        assert weight == 0.9

    def test_detect_critical_indicator_mandatory(self, analyzer_no_defaults):
        """Test detection of 'mandatory' as critical indicator."""
        text = "Java proficiency is mandatory for backend development."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Java")

        assert weight == 0.9

    def test_detect_preferred_indicator_preferred(self, analyzer_no_defaults):
        """Test detection of 'preferred' as preferred indicator."""
        text = "TypeScript experience is preferred but not required."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "TypeScript")

        assert weight == 0.4

    def test_detect_preferred_indicator_nice_to_have(self, analyzer_no_defaults):
        """Test detection of 'nice to have' as preferred indicator."""
        text = "Knowledge of Kubernetes is nice to have for container orchestration."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Kubernetes")

        assert weight == 0.4

    def test_detect_preferred_indicator_bonus(self, analyzer_no_defaults):
        """Test detection of 'bonus' as preferred indicator."""
        text = "GraphQL experience is a bonus for API development."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "GraphQL")

        assert weight == 0.4

    def test_detect_preferred_indicator_plus(self, analyzer_no_defaults):
        """Test detection of 'plus' as preferred indicator."""
        text = "Familiarity with Redis is a plus for caching solutions."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Redis")

        assert weight == 0.4

    def test_default_weight_no_indicators(self, analyzer_no_defaults):
        """Test default weight assignment when no indicators are present."""
        text = "We are looking for someone with Python experience."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Python")

        assert weight == 0.5

    def test_default_weight_from_config(self, analyzer_with_defaults):
        """Test default weight from config when no indicators are present."""
        text = "We need someone with Python skills for data analysis."
        weight = analyzer_with_defaults.detect_importance_indicators(
            text, "Python")

        # Should use default weight from config (0.7)
        assert weight == 0.7

    def test_multiple_mentions_different_indicators(self, analyzer_no_defaults):
        """Test handling of multiple skill mentions with different indicators."""
        text = """
        Python is preferred for scripting tasks.
        However, Python is required for our machine learning pipeline.
        """
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Python")

        # Should use the highest weight found (required = 0.9)
        assert weight == 0.9

    def test_multiple_mentions_same_indicator(self, analyzer_no_defaults):
        """Test handling of multiple skill mentions with same indicator."""
        text = """
        JavaScript is required for frontend development.
        JavaScript is also required for Node.js backend services.
        """
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "JavaScript")

        assert weight == 0.9

    def test_context_extraction_accuracy(self, analyzer_no_defaults):
        """Test that context extraction works within the specified window."""
        # Create text where indicator is just within context window
        text = "A" * 40 + " required " + "A" * 5 + " Python " + "A" * 100
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Python")

        # Should detect 'required' within 50-character window
        assert weight == 0.9

    def test_context_extraction_outside_window(self, analyzer_no_defaults):
        """Test that indicators outside context window are not detected."""
        # Create text where indicator is outside context window
        text = "required " + "A" * 60 + " Python " + "A" * 100
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Python")

        # Should not detect 'required' (too far away)
        assert weight == 0.5

    def test_case_insensitive_detection(self, analyzer_no_defaults):
        """Test that indicator detection is case-insensitive."""
        text1 = "PYTHON is REQUIRED for this role."
        text2 = "python is required for this role."
        text3 = "Python is Required for this role."

        weight1 = analyzer_no_defaults.detect_importance_indicators(
            text1, "Python")
        weight2 = analyzer_no_defaults.detect_importance_indicators(
            text2, "PYTHON")
        weight3 = analyzer_no_defaults.detect_importance_indicators(
            text3, "python")

        assert weight1 == 0.9
        assert weight2 == 0.9
        assert weight3 == 0.9

    def test_skill_not_in_text(self, analyzer_with_defaults):
        """Test behavior when skill is not mentioned in text."""
        text = "We need JavaScript and React developers."
        weight = analyzer_with_defaults.detect_importance_indicators(
            text, "Python")

        # Should return default weight from config
        assert weight == 0.7

    def test_skill_not_in_text_no_config(self, analyzer_no_defaults):
        """Test behavior when skill is not in text and not in config."""
        text = "We need JavaScript and React developers."
        weight = analyzer_no_defaults.detect_importance_indicators(
            text, "Python")

        # Should return fallback default weight
        assert weight == 0.5

    def test_analyze_job_description_with_skills(self, analyzer_no_defaults):
        """Test analyzing a complete job description with multiple skills."""
        text = """
        We are seeking a Senior Software Engineer with the following qualifications:
        - Python is required for backend development
        - JavaScript experience is preferred for frontend work
        - AWS knowledge is essential for cloud infrastructure
        - Docker familiarity is a plus
        """
        skills = ["Python", "JavaScript", "AWS", "Docker"]

        weights = analyzer_no_defaults.analyze_job_description(text, skills)

        assert weights["Python"] == 0.9  # required
        assert weights["JavaScript"] == 0.4  # preferred
        assert weights["AWS"] == 0.9  # essential
        assert weights["Docker"] == 0.4  # plus

    def test_analyze_job_description_empty_text(self, analyzer_with_defaults):
        """Test analyzing with empty job description text."""
        weights = analyzer_with_defaults.analyze_job_description("", [
                                                                 "Python"])

        # Should return default weights
        assert weights["Python"] == 0.7

    def test_analyze_job_description_none_text(self, analyzer_with_defaults):
        """Test analyzing with None as job description text."""
        weights = analyzer_with_defaults.analyze_job_description(None, [
                                                                 "Python"])

        # Should return default weights
        assert weights["Python"] == 0.7

    def test_analyze_job_description_empty_skills(self, analyzer_no_defaults):
        """Test analyzing with empty skills list."""
        text = "Python is required for this position."
        weights = analyzer_no_defaults.analyze_job_description(text, [])

        assert weights == {}

    def test_analyze_job_description_none_skills(self, analyzer_no_defaults):
        """Test analyzing with None as skills list."""
        text = "Python is required for this position."
        weights = analyzer_no_defaults.analyze_job_description(text, None)

        assert weights == {}

    def test_analyze_job_description_invalid_skills(self, analyzer_no_defaults):
        """Test analyzing with invalid skill entries."""
        text = "Python is required. JavaScript is preferred."
        skills = ["Python", "", None, "JavaScript", 123]

        weights = analyzer_no_defaults.analyze_job_description(text, skills)

        # Should only process valid skills
        assert "Python" in weights
        assert "JavaScript" in weights
        assert len(weights) == 2

    def test_get_default_weights_with_config(self, analyzer_with_defaults):
        """Test getting default weights from configuration."""
        skills = ["Python", "JavaScript", "AWS"]
        weights = analyzer_with_defaults.get_default_weights(skills)

        assert weights["Python"] == 0.7
        assert weights["JavaScript"] == 0.7
        assert weights["AWS"] == 0.6

    def test_get_default_weights_without_config(self, analyzer_no_defaults):
        """Test getting default weights without configuration."""
        skills = ["Python", "JavaScript", "UnknownSkill"]
        weights = analyzer_no_defaults.get_default_weights(skills)

        # All should get fallback default weight
        assert weights["Python"] == 0.5
        assert weights["JavaScript"] == 0.5
        assert weights["UnknownSkill"] == 0.5

    def test_get_default_weights_mixed_config(self, analyzer_with_defaults):
        """Test getting default weights with some skills in config, some not."""
        skills = ["Python", "UnknownSkill"]
        weights = analyzer_with_defaults.get_default_weights(skills)

        assert weights["Python"] == 0.7  # from config
        assert weights["UnknownSkill"] == 0.5  # fallback

    def test_get_default_weights_empty_list(self, analyzer_with_defaults):
        """Test getting default weights with empty skills list."""
        weights = analyzer_with_defaults.get_default_weights([])

        assert weights == {}

    def test_get_default_weights_none(self, analyzer_with_defaults):
        """Test getting default weights with None."""
        weights = analyzer_with_defaults.get_default_weights(None)

        assert weights == {}

    def test_get_default_weights_invalid_skills(self, analyzer_with_defaults):
        """Test getting default weights with invalid skill entries."""
        skills = ["Python", "", None, 123, "JavaScript"]
        weights = analyzer_with_defaults.get_default_weights(skills)

        # Should only process valid skills
        assert "Python" in weights
        assert "JavaScript" in weights
        assert len(weights) == 2

    def test_invalid_json_structure_missing_skill_weights(self):
        """Test handling of JSON file with missing skill_weights key."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid structure
        json.dump({"invalid_key": {}}, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should handle gracefully with fallback weights
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_invalid_json_structure_non_dict_skill_weights(self):
        """Test handling of JSON file with non-dict skill_weights."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid structure
        json.dump({"skill_weights": "not_a_dict"}, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should handle gracefully with fallback weights
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_invalid_weight_values_clamping(self):
        """Test that invalid weight values cause validation failure."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "Python": 1.5,  # Too high
                "JavaScript": -0.3,  # Too low
                "Java": 0.7  # Valid
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            weights = analyzer.get_default_weights(
                ["Python", "JavaScript", "Java"])

            # With strict validation, out-of-range values cause validation failure
            # Should result in fallback weights
            assert weights["Python"] == 0.5
            assert weights["JavaScript"] == 0.5
            assert weights["Java"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_invalid_weight_non_numeric(self):
        """Test handling of non-numeric weight values."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "Python": "high",  # Invalid
                "JavaScript": 0.7  # Valid
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            weights = analyzer.get_default_weights(["Python", "JavaScript"])

            # With strict validation, non-numeric values cause validation failure
            # Should result in fallback weights for all skills
            assert weights["Python"] == 0.5
            assert weights["JavaScript"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_invalid_skill_names_in_config(self):
        """Test handling of invalid skill names in configuration."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "": 0.5,  # Empty skill name
                "Python": 0.7,  # Valid
                123: 0.6  # Non-string key (will be converted by JSON)
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should load valid entries only
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.7
        finally:
            os.unlink(temp_file.name)

    def test_malformed_json_file(self):
        """Test handling of malformed JSON file."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid JSON
        temp_file.write("{ invalid json }")
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should handle gracefully with fallback weights
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_word_boundary_matching(self, analyzer_no_defaults):
        """Test that skill matching respects word boundaries."""
        text = "We need JavaScript developers, not Java developers."

        weight_js = analyzer_no_defaults.detect_importance_indicators(
            text, "JavaScript")
        weight_java = analyzer_no_defaults.detect_importance_indicators(
            text, "Java")

        # Both should get default weight (no indicators)
        # But Java should not match "JavaScript"
        assert weight_js == 0.5
        assert weight_java == 0.5

    def test_complex_job_description(self, analyzer_no_defaults):
        """Test with a realistic, complex job description."""
        text = """
        Senior Full Stack Developer

        We are looking for an experienced developer to join our team.

        Required Skills:
        - Python is required for backend development with Django
        - JavaScript and React are essential for our frontend
        - SQL database experience is mandatory

        Preferred Skills:
        - AWS or Azure cloud experience is preferred
        - Docker and Kubernetes knowledge is a plus
        - GraphQL experience is nice to have

        The ideal candidate will have strong problem-solving skills.
        """
        skills = ["Python", "JavaScript", "React", "SQL",
                  "AWS", "Docker", "Kubernetes", "GraphQL"]

        weights = analyzer_no_defaults.analyze_job_description(text, skills)

        # Required/essential/mandatory skills
        assert weights["Python"] == 0.9
        assert weights["JavaScript"] == 0.9
        assert weights["React"] == 0.9
        assert weights["SQL"] == 0.9

        # Preferred/plus/nice to have skills
        assert weights["AWS"] == 0.4
        assert weights["Docker"] == 0.4
        assert weights["Kubernetes"] == 0.4
        assert weights["GraphQL"] == 0.4

    def test_validation_invalid_root_structure(self):
        """Test validation with invalid root structure (not an object)."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        # Write invalid structure (array instead of object)
        json.dump([], temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should handle gracefully with fallback weights
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_validation_weight_out_of_range_high(self):
        """Test validation with weight value above 1.0."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "Python": 2.5
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should handle gracefully with fallback weights due to validation error
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_validation_weight_out_of_range_low(self):
        """Test validation with weight value below 0.0."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "Python": -0.5
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should handle gracefully with fallback weights due to validation error
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.5
        finally:
            os.unlink(temp_file.name)

    def test_validation_comment_fields_allowed(self):
        """Test that comment fields (starting with underscore) are allowed."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "skill_weights": {
                "_comment": "This is a comment",
                "_note": "Another comment",
                "Python": 0.7,
                "JavaScript": 0.6
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should load successfully, ignoring comment fields
            weights = analyzer.get_default_weights(["Python", "JavaScript"])
            assert weights["Python"] == 0.7
            assert weights["JavaScript"] == 0.6
        finally:
            os.unlink(temp_file.name)

    def test_validation_documentation_field_allowed(self):
        """Test that _documentation field is allowed."""
        temp_file = tempfile.NamedTemporaryFile(
            mode='w', delete=False, suffix='.json'
        )

        weights_data = {
            "_documentation": {
                "description": "Default weights for skills"
            },
            "skill_weights": {
                "Python": 0.7
            }
        }

        json.dump(weights_data, temp_file)
        temp_file.close()

        try:
            analyzer = ImportanceWeightAnalyzer(
                default_weights_path=temp_file.name)

            # Should load successfully
            weights = analyzer.get_default_weights(["Python"])
            assert weights["Python"] == 0.7
        finally:
            os.unlink(temp_file.name)

    def test_validation_valid_configuration(self, temp_weights_file):
        """Test that valid configuration passes validation."""
        analyzer = ImportanceWeightAnalyzer(
            default_weights_path=temp_weights_file)

        # Should load successfully
        weights = analyzer.get_default_weights(
            ["Python", "JavaScript", "AWS"])
        assert weights["Python"] == 0.7
        assert weights["JavaScript"] == 0.7
        assert weights["AWS"] == 0.6
