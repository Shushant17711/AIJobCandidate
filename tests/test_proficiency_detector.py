"""
Unit tests for the ProficiencyDetector module.
"""

import pytest
from src.proficiency_detector import ProficiencyDetector


class TestProficiencyDetector:
    """Test suite for ProficiencyDetector class."""

    @pytest.fixture
    def detector(self):
        """Create a ProficiencyDetector instance for testing."""
        return ProficiencyDetector()

    # Test explicit proficiency keyword detection

    def test_detect_expert_keyword_expert(self, detector):
        """Test detection of 'expert' keyword."""
        text = "I am an expert in Python programming with extensive experience."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_detect_expert_keyword_advanced(self, detector):
        """Test detection of 'advanced' keyword."""
        text = "Advanced JavaScript skills with React and Node.js."
        proficiency = detector.detect_proficiency(text, "JavaScript")
        assert proficiency == "expert"

    def test_detect_expert_keyword_proficient(self, detector):
        """Test detection of 'proficient' keyword."""
        text = "Proficient in AWS cloud services and infrastructure."
        proficiency = detector.detect_proficiency(text, "AWS")
        assert proficiency == "expert"

    def test_detect_intermediate_keyword_intermediate(self, detector):
        """Test detection of 'intermediate' keyword."""
        text = "Intermediate knowledge of Docker containerization."
        proficiency = detector.detect_proficiency(text, "Docker")
        assert proficiency == "intermediate"

    def test_detect_intermediate_keyword_experienced(self, detector):
        """Test detection of 'experienced' keyword."""
        text = "Experienced with SQL databases and query optimization."
        proficiency = detector.detect_proficiency(text, "SQL")
        assert proficiency == "intermediate"

    def test_detect_beginner_keyword_beginner(self, detector):
        """Test detection of 'beginner' keyword."""
        text = "Beginner level understanding of Kubernetes orchestration."
        proficiency = detector.detect_proficiency(text, "Kubernetes")
        assert proficiency == "beginner"

    def test_detect_beginner_keyword_basic(self, detector):
        """Test detection of 'basic' keyword."""
        text = "Basic familiarity with GraphQL API development."
        proficiency = detector.detect_proficiency(text, "GraphQL")
        assert proficiency == "beginner"

    def test_detect_beginner_keyword_familiar(self, detector):
        """Test detection of 'familiar' keyword."""
        text = "Familiar with TypeScript for frontend development."
        proficiency = detector.detect_proficiency(text, "TypeScript")
        assert proficiency == "beginner"

    def test_detect_beginner_keyword_learning(self, detector):
        """Test detection of 'learning' keyword."""
        text = "Currently learning Rust programming language."
        proficiency = detector.detect_proficiency(text, "Rust")
        assert proficiency == "beginner"

    # Test years-based proficiency inference

    def test_detect_from_years_expert_5_years(self, detector):
        """Test expert proficiency from 5 years of experience."""
        proficiency = detector.detect_from_years(5)
        assert proficiency == "expert"

    def test_detect_from_years_expert_10_years(self, detector):
        """Test expert proficiency from 10 years of experience."""
        proficiency = detector.detect_from_years(10)
        assert proficiency == "expert"

    def test_detect_from_years_intermediate_2_years(self, detector):
        """Test intermediate proficiency from 2 years of experience."""
        proficiency = detector.detect_from_years(2)
        assert proficiency == "intermediate"

    def test_detect_from_years_intermediate_4_years(self, detector):
        """Test intermediate proficiency from 4 years of experience."""
        proficiency = detector.detect_from_years(4)
        assert proficiency == "intermediate"

    def test_detect_from_years_beginner_0_years(self, detector):
        """Test beginner proficiency from 0 years of experience."""
        proficiency = detector.detect_from_years(0)
        assert proficiency == "beginner"

    def test_detect_from_years_beginner_1_year(self, detector):
        """Test beginner proficiency from 1 year of experience."""
        proficiency = detector.detect_from_years(1)
        assert proficiency == "beginner"

    def test_detect_from_years_in_context_5_years(self, detector):
        """Test years detection from context with '5 years' pattern."""
        text = "5 years of experience with Python in data science projects."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_detect_from_years_in_context_3_years(self, detector):
        """Test years detection from context with '3 years' pattern."""
        text = "3 years experience in JavaScript development."
        proficiency = detector.detect_proficiency(text, "JavaScript")
        assert proficiency == "intermediate"

    def test_detect_from_years_in_context_1_year(self, detector):
        """Test years detection from context with '1 year' pattern."""
        text = "1 year of experience with Docker containers."
        proficiency = detector.detect_proficiency(text, "Docker")
        assert proficiency == "beginner"

    def test_detect_from_years_in_context_plus_notation(self, detector):
        """Test years detection with '5+' notation."""
        text = "5+ years working with AWS cloud infrastructure."
        proficiency = detector.detect_proficiency(text, "AWS")
        assert proficiency == "expert"

    def test_detect_from_years_in_context_yrs_abbreviation(self, detector):
        """Test years detection with 'yrs' abbreviation."""
        text = "7 yrs of Java enterprise application development."
        proficiency = detector.detect_proficiency(text, "Java")
        assert proficiency == "expert"

    # Test action verb analysis

    def test_detect_expert_verb_led(self, detector):
        """Test expert proficiency from 'led' action verb."""
        text = "Led the development of Python microservices architecture."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_detect_expert_verb_architected(self, detector):
        """Test expert proficiency from 'architected' action verb."""
        text = "Architected scalable JavaScript applications using React."
        proficiency = detector.detect_proficiency(text, "JavaScript")
        assert proficiency == "expert"

    def test_detect_expert_verb_designed(self, detector):
        """Test expert proficiency from 'designed' action verb."""
        text = "Designed and implemented AWS cloud solutions."
        proficiency = detector.detect_proficiency(text, "AWS")
        assert proficiency == "expert"

    def test_detect_expert_verb_mentored(self, detector):
        """Test expert proficiency from 'mentored' action verb."""
        text = "Mentored junior developers in Docker best practices."
        proficiency = detector.detect_proficiency(text, "Docker")
        assert proficiency == "expert"

    def test_detect_beginner_verb_assisted(self, detector):
        """Test beginner proficiency from 'assisted' action verb."""
        text = "Assisted senior developers with Python scripting tasks."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "beginner"

    def test_detect_beginner_verb_supported(self, detector):
        """Test beginner proficiency from 'supported' action verb."""
        text = "Supported the team with JavaScript debugging."
        proficiency = detector.detect_proficiency(text, "JavaScript")
        assert proficiency == "beginner"

    def test_detect_beginner_verb_learned(self, detector):
        """Test beginner proficiency from 'learned' action verb."""
        text = "Learned Kubernetes during internship project."
        proficiency = detector.detect_proficiency(text, "Kubernetes")
        assert proficiency == "beginner"

    def test_detect_beginner_verb_helped(self, detector):
        """Test beginner proficiency from 'helped' action verb."""
        text = "Helped with SQL database migrations."
        proficiency = detector.detect_proficiency(text, "SQL")
        assert proficiency == "beginner"

    # Test default proficiency assignment

    def test_default_proficiency_no_indicators(self, detector):
        """Test default intermediate proficiency when no indicators present."""
        text = "Used Python for various projects."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "intermediate"

    def test_default_proficiency_skill_not_found(self, detector):
        """Test default proficiency when skill not found in text."""
        text = "Experienced with JavaScript and React development."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "intermediate"

    def test_default_proficiency_empty_text(self, detector):
        """Test default proficiency with empty text."""
        proficiency = detector.detect_proficiency("", "Python")
        assert proficiency == "intermediate"

    def test_default_proficiency_none_text(self, detector):
        """Test default proficiency with None text."""
        proficiency = detector.detect_proficiency(None, "Python")
        assert proficiency == "intermediate"

    def test_default_proficiency_invalid_skill(self, detector):
        """Test default proficiency with invalid skill."""
        text = "Python development experience."
        proficiency = detector.detect_proficiency(text, "")
        assert proficiency == "intermediate"

    # Test proficiency bonus calculation

    def test_proficiency_bonus_expert(self, detector):
        """Test proficiency bonus for expert level."""
        bonus = detector.get_proficiency_bonus("expert")
        assert bonus == 0.2

    def test_proficiency_bonus_intermediate(self, detector):
        """Test proficiency bonus for intermediate level."""
        bonus = detector.get_proficiency_bonus("intermediate")
        assert bonus == 0.0

    def test_proficiency_bonus_beginner(self, detector):
        """Test proficiency bonus for beginner level."""
        bonus = detector.get_proficiency_bonus("beginner")
        assert bonus == 0.0

    def test_proficiency_bonus_case_insensitive(self, detector):
        """Test proficiency bonus is case-insensitive."""
        assert detector.get_proficiency_bonus("EXPERT") == 0.2
        assert detector.get_proficiency_bonus("Expert") == 0.2
        assert detector.get_proficiency_bonus("ExPeRt") == 0.2

    def test_proficiency_bonus_invalid_level(self, detector):
        """Test proficiency bonus with invalid level."""
        bonus = detector.get_proficiency_bonus("invalid")
        assert bonus == 0.0

    def test_proficiency_bonus_empty_string(self, detector):
        """Test proficiency bonus with empty string."""
        bonus = detector.get_proficiency_bonus("")
        assert bonus == 0.0

    def test_proficiency_bonus_none(self, detector):
        """Test proficiency bonus with None."""
        bonus = detector.get_proficiency_bonus(None)
        assert bonus == 0.0

    # Test handling of conflicting indicators

    def test_conflicting_indicators_expert_wins(self, detector):
        """Test that expert indicator takes precedence over beginner."""
        text = "Assisted with basic Python tasks, but later led advanced Python projects."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_conflicting_indicators_years_and_keyword(self, detector):
        """Test conflicting years (beginner) and keyword (expert)."""
        text = "1 year of experience, but expert level JavaScript skills."
        proficiency = detector.detect_proficiency(text, "JavaScript")
        assert proficiency == "expert"

    def test_conflicting_indicators_verb_and_keyword(self, detector):
        """Test conflicting verb (beginner) and keyword (expert)."""
        text = "Assisted team with AWS, demonstrating advanced cloud expertise."
        proficiency = detector.detect_proficiency(text, "AWS")
        assert proficiency == "expert"

    def test_multiple_mentions_different_proficiencies(self, detector):
        """Test multiple skill mentions with different proficiency indicators."""
        text = """
        Started with basic Python knowledge.
        After 6 years, became expert in Python development.
        """
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    # Test context window

    def test_context_window_within_range(self, detector):
        """Test that indicators within context window are detected."""
        # Create text where indicator is within 100 characters of skill
        text = "A" * 50 + " expert " + "A" * 30 + " Python " + "A" * 200
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_context_window_outside_range(self, detector):
        """Test that indicators outside context window are not detected."""
        # Create text where indicator is more than 100 characters away
        text = "expert " + "A" * 120 + " Python " + "A" * 200
        proficiency = detector.detect_proficiency(text, "Python")
        # Should not detect 'expert' (too far away), default to intermediate
        assert proficiency == "intermediate"

    # Test case sensitivity

    def test_case_insensitive_skill_matching(self, detector):
        """Test that skill matching is case-insensitive."""
        text1 = "Expert in PYTHON programming."
        text2 = "Expert in python programming."
        text3 = "Expert in Python programming."

        assert detector.detect_proficiency(text1, "Python") == "expert"
        assert detector.detect_proficiency(text2, "PYTHON") == "expert"
        assert detector.detect_proficiency(text3, "python") == "expert"

    def test_case_insensitive_keyword_detection(self, detector):
        """Test that keyword detection is case-insensitive."""
        text1 = "EXPERT in Python programming."
        text2 = "expert in Python programming."
        text3 = "Expert in Python programming."

        assert detector.detect_proficiency(text1, "Python") == "expert"
        assert detector.detect_proficiency(text2, "Python") == "expert"
        assert detector.detect_proficiency(text3, "Python") == "expert"

    # Test word boundary matching

    def test_word_boundary_skill_matching(self, detector):
        """Test that skill matching respects word boundaries."""
        text = "I have JavaScript experience. I don't know Java."

        proficiency_js = detector.detect_proficiency(text, "JavaScript")
        proficiency_java = detector.detect_proficiency(text, "Java")

        # JavaScript should be found
        assert proficiency_js == "intermediate"
        # Java should be found separately (not matching JavaScript)
        assert proficiency_java == "intermediate"

    def test_word_boundary_keyword_matching(self, detector):
        """Test that keyword matching respects word boundaries."""
        text = "Superexpert in Python programming."  # 'expert' is part of another word
        proficiency = detector.detect_proficiency(text, "Python")
        # Should not detect 'expert' as it's part of 'superexpert'
        assert proficiency == "intermediate"

    # Test complex realistic scenarios

    def test_realistic_resume_expert_profile(self, detector):
        """Test with realistic expert-level resume text."""
        text = """
        Senior Software Engineer
        
        Led the development of Python-based microservices architecture
        serving 10M+ users. Architected scalable solutions using AWS.
        8 years of experience with Python, Django, and Flask.
        Mentored team of 5 junior developers.
        """

        proficiency_python = detector.detect_proficiency(text, "Python")
        proficiency_aws = detector.detect_proficiency(text, "AWS")

        assert proficiency_python == "expert"
        assert proficiency_aws == "expert"

    def test_realistic_resume_intermediate_profile(self, detector):
        """Test with realistic intermediate-level resume text."""
        text = """
        Software Developer
        
        Developed web applications using JavaScript and React.
        3 years of experience in frontend development.
        Solid understanding of modern web technologies.
        """

        proficiency_js = detector.detect_proficiency(text, "JavaScript")
        proficiency_react = detector.detect_proficiency(text, "React")

        assert proficiency_js == "intermediate"
        assert proficiency_react == "intermediate"

    def test_realistic_resume_beginner_profile(self, detector):
        """Test with realistic beginner-level resume text."""
        text = """
        Junior Developer
        
        Assisted senior developers with Python scripting tasks.
        Basic knowledge of Docker containerization.
        1 year of experience in software development.
        Learning cloud technologies and DevOps practices.
        """

        proficiency_python = detector.detect_proficiency(text, "Python")
        proficiency_docker = detector.detect_proficiency(text, "Docker")

        assert proficiency_python == "beginner"
        assert proficiency_docker == "beginner"

    def test_realistic_resume_mixed_proficiencies(self, detector):
        """Test with resume containing mixed proficiency levels."""
        text = """
        Full Stack Developer
        
        Expert in Python with 7 years of backend development experience.
        Led the design of RESTful APIs and microservices using Python frameworks.
        
        ========================================
        
        Frontend Development: Intermediate JavaScript skills with 3 years of React development.
        Developed several web applications using modern JavaScript frameworks.
        
        ========================================
        
        Basic familiarity with Kubernetes, currently learning container orchestration.
        """

        proficiency_python = detector.detect_proficiency(text, "Python")
        proficiency_js = detector.detect_proficiency(text, "JavaScript")
        proficiency_k8s = detector.detect_proficiency(text, "Kubernetes")

        assert proficiency_python == "expert"
        assert proficiency_js == "intermediate"
        assert proficiency_k8s == "beginner"

    # Test edge cases

    def test_detect_from_years_negative_years(self, detector):
        """Test years detection with negative value."""
        proficiency = detector.detect_from_years(-5)
        assert proficiency == "intermediate"

    def test_detect_from_years_float_years(self, detector):
        """Test years detection with float value."""
        proficiency = detector.detect_from_years(5.5)
        assert proficiency == "expert"

    def test_detect_from_years_invalid_type(self, detector):
        """Test years detection with invalid type."""
        proficiency = detector.detect_from_years("five")
        assert proficiency == "intermediate"

    def test_detect_from_context_empty_context(self, detector):
        """Test context detection with empty string."""
        proficiency = detector.detect_from_context("")
        assert proficiency is None

    def test_detect_from_context_none_context(self, detector):
        """Test context detection with None."""
        proficiency = detector.detect_from_context(None)
        assert proficiency is None

    def test_skill_at_beginning_of_text(self, detector):
        """Test skill mention at the very beginning of text."""
        text = "Python expert with 10 years of experience."
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_skill_at_end_of_text(self, detector):
        """Test skill mention at the very end of text."""
        text = "10 years of expert-level experience with Python"
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"

    def test_multiple_skills_in_same_context(self, detector):
        """Test multiple skills mentioned in same context."""
        text = "Expert in Python and JavaScript with 8 years of experience."

        proficiency_python = detector.detect_proficiency(text, "Python")
        proficiency_js = detector.detect_proficiency(text, "JavaScript")

        # Both should benefit from the expert indicator and years
        assert proficiency_python == "expert"
        assert proficiency_js == "expert"

    def test_special_characters_in_skill_name(self, detector):
        """Test skill names with special characters."""
        text = "Expert in C++ programming with 6 years of experience."
        proficiency = detector.detect_proficiency(text, "C++")
        assert proficiency == "expert"

    def test_skill_with_version_number(self, detector):
        """Test skill with version number."""
        text = "Advanced Python 3 development skills."
        # Should match "Python" even though text has "Python 3"
        proficiency = detector.detect_proficiency(text, "Python")
        assert proficiency == "expert"
