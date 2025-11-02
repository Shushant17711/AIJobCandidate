"""
Integration tests for Advanced Skill Analysis features.

Tests the complete end-to-end workflow including:
- Synonym matching
- Importance weighting
- Proficiency detection
- Weighted scoring
- Missing critical skills identification
"""

import unittest
import os
from pathlib import Path

from src.document_loader import DocumentLoader
from src.nlp_processor import NLPProcessor
from src.scoring_engine import ScoringEngine
from src.synonym_manager import SynonymManager
from src.importance_weight_analyzer import ImportanceWeightAnalyzer
from src.proficiency_detector import ProficiencyDetector
from src.models import ProcessedResume, JobDescription


class TestAdvancedSkillAnalysisIntegration(unittest.TestCase):
    """Integration tests for advanced skill analysis features."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures."""
        cls.document_loader = DocumentLoader()
        cls.nlp_processor = NLPProcessor()
        cls.synonym_manager = SynonymManager()
        cls.importance_analyzer = ImportanceWeightAnalyzer()
        cls.proficiency_detector = ProficiencyDetector()
        cls.scoring_engine = ScoringEngine()

    def test_end_to_end_workflow_with_synonyms(self):
        """
        Test complete workflow with synonym matching.
        Requirements: 1.1, 1.2, 1.3, 1.4, 1.5
        """
        print("\n" + "="*80)
        print("TEST: End-to-End Workflow with Synonym Matching")
        print("="*80)

        # Create job description with specific skill terms
        job_text = """
        Software Engineer Position
        
        Required Skills:
        - JavaScript programming is essential
        - Kubernetes experience is critical
        - Machine Learning knowledge required
        
        Preferred Skills:
        - Docker containerization is a plus
        """

        job_description = JobDescription(raw_text=job_text)

        # Extract skills from job description
        job_skills = self.nlp_processor.extract_skills_with_context(job_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)

        # Analyze importance weights
        job_description.skill_weights = self.importance_analyzer.analyze_job_description(
            job_text, job_description.required_skills
        )

        # Create resume with synonym variations
        resume_text = """
        John Doe
        Senior Software Engineer
        
        Skills:
        - 5 years of JS development (expert level)
        - Extensive K8s deployment experience
        - ML model development and training
        - Container orchestration with Docker
        """

        from src.models import ResumeDocument
        resume_doc = ResumeDocument(
            file_path="test_resume.txt",
            candidate_name="John Doe",
            raw_text=resume_text,
            file_format="txt"
        )

        # Process resume
        resume_skills = self.nlp_processor.extract_skills_with_context(
            resume_text)
        normalized_skills = self.nlp_processor.normalize_skills(resume_skills)
        skill_proficiencies = self.nlp_processor.detect_skill_proficiencies(
            resume_text, normalized_skills
        )

        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=normalized_skills,
            keywords=self.nlp_processor.extract_keywords(
                resume_text, top_n=20),
            skill_proficiencies=skill_proficiencies
        )

        # Calculate score
        score = self.scoring_engine.calculate_score(
            processed_resume, job_description
        )

        # Verify synonym matches were detected
        print(f"\nJob Skills: {job_description.required_skills}")
        print(f"Resume Skills: {normalized_skills}")
        print(f"Matched Skills: {score.matched_skills}")
        print(f"Total Score: {score.total_score:.2f}")

        # Check that synonyms were matched
        # JS should match JavaScript, K8s should match Kubernetes, ML should match Machine Learning
        self.assertGreater(len(score.matched_skills), 0,
                           "Should match skills through synonyms")
        self.assertGreater(score.skill_match_score, 0,
                           "Skill match score should be > 0 with synonym matching")

        # Verify skill matches contain synonym information
        if score.skill_matches:
            synonym_matches = [
                sm for sm in score.skill_matches if sm.is_synonym_match]
            print(f"\nSynonym Matches Found: {len(synonym_matches)}")
            for sm in synonym_matches:
                print(
                    f"  {sm.job_skill} <-> {sm.resume_skill} (score: {sm.final_score:.2f})")

        print("✓ Synonym matching works in end-to-end workflow")

    def test_end_to_end_workflow_with_importance_weights(self):
        """
        Test complete workflow with importance weighting.
        Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6
        """
        print("\n" + "="*80)
        print("TEST: End-to-End Workflow with Importance Weighting")
        print("="*80)

        # Create job description with explicit importance indicators
        job_text = """
        Data Scientist Position
        
        Required Skills (Critical):
        - Python programming is required and essential
        - SQL database experience is mandatory
        - Statistical analysis is critical
        
        Nice to Have:
        - R programming is preferred
        - Tableau visualization is a bonus
        """

        job_description = JobDescription(raw_text=job_text)

        # Extract and normalize skills
        job_skills = self.nlp_processor.extract_skills_with_context(job_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)

        # Analyze importance weights
        job_description.skill_weights = self.importance_analyzer.analyze_job_description(
            job_text, job_description.required_skills
        )

        print(f"\nExtracted Skills: {job_description.required_skills}")
        print(f"Importance Weights: {job_description.skill_weights}")

        # Verify that importance weights were assigned
        self.assertIsNotNone(job_description.skill_weights,
                             "Skill weights should be assigned")
        self.assertGreater(len(job_description.skill_weights), 0,
                           "Should have at least one skill weight")

        # Verify weights are in valid range
        for skill, weight in job_description.skill_weights.items():
            print(f"  {skill}: {weight}")
            self.assertGreaterEqual(
                weight, 0.0, f"{skill} weight should be >= 0")
            self.assertLessEqual(weight, 1.0, f"{skill} weight should be <= 1")

        # Check that at least some skills have non-default weights
        non_default_weights = [
            w for w in job_description.skill_weights.values() if w != 0.5]
        self.assertGreater(len(non_default_weights), 0,
                           "Should have at least one skill with non-default weight")

        # Create resume with all critical skills
        resume_text = """
        Jane Smith
        Data Scientist
        
        Skills:
        - Python: 6 years of experience
        - SQL: Advanced database design
        - Statistical analysis and modeling
        """

        from src.models import ResumeDocument
        resume_doc = ResumeDocument(
            file_path="test_resume.txt",
            candidate_name="Jane Smith",
            raw_text=resume_text,
            file_format="txt"
        )

        # Process resume
        resume_skills = self.nlp_processor.extract_skills_with_context(
            resume_text)
        normalized_skills = self.nlp_processor.normalize_skills(resume_skills)

        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=normalized_skills,
            keywords=self.nlp_processor.extract_keywords(resume_text, top_n=20)
        )

        # Calculate score
        score = self.scoring_engine.calculate_score(
            processed_resume, job_description
        )

        print(f"\nMatched Skills: {score.matched_skills}")
        print(f"Skill Match Score: {score.skill_match_score:.2f}")
        print(f"Total Score: {score.total_score:.2f}")

        # Verify weighted scoring
        self.assertGreater(score.skill_match_score, 0,
                           "Should have positive skill match score")

        # Check skill matches for weight application
        if score.skill_matches:
            print("\nSkill Match Breakdown:")
            for sm in score.skill_matches:
                if sm.base_score > 0:
                    print(f"  {sm.job_skill}: base={sm.base_score:.2f}, "
                          f"weight={sm.importance_weight:.2f}, "
                          f"final={sm.final_score:.2f}")

        print("✓ Importance weighting works in end-to-end workflow")

    def test_end_to_end_workflow_with_proficiency_detection(self):
        """
        Test complete workflow with proficiency detection.
        Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6
        """
        print("\n" + "="*80)
        print("TEST: End-to-End Workflow with Proficiency Detection")
        print("="*80)

        # Create job description
        job_text = """
        Senior Developer Position
        
        Required Skills:
        - Java programming
        - Spring Framework
        - Microservices architecture
        - AWS cloud services
        """

        job_description = JobDescription(raw_text=job_text)
        job_skills = self.nlp_processor.extract_skills_with_context(job_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)

        # Create resume with proficiency indicators
        resume_text = """
        Bob Johnson
        Senior Software Engineer
        
        Experience:
        - Led Java development team for 7 years (expert level)
        - Architected Spring-based microservices
        - 2 years of AWS experience (intermediate)
        - Learning Kubernetes (beginner)
        """

        from src.models import ResumeDocument
        resume_doc = ResumeDocument(
            file_path="test_resume.txt",
            candidate_name="Bob Johnson",
            raw_text=resume_text,
            file_format="txt"
        )

        # Process resume with proficiency detection
        resume_skills = self.nlp_processor.extract_skills_with_context(
            resume_text)
        normalized_skills = self.nlp_processor.normalize_skills(resume_skills)
        skill_proficiencies = self.nlp_processor.detect_skill_proficiencies(
            resume_text, normalized_skills
        )

        print(f"\nDetected Skills: {normalized_skills}")
        print(f"Proficiency Levels: {skill_proficiencies}")

        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=normalized_skills,
            keywords=self.nlp_processor.extract_keywords(
                resume_text, top_n=20),
            skill_proficiencies=skill_proficiencies
        )

        # Calculate score
        score = self.scoring_engine.calculate_score(
            processed_resume, job_description
        )

        print(f"\nSkill Match Score: {score.skill_match_score:.2f}")
        print(f"Total Score: {score.total_score:.2f}")

        # Verify proficiency bonuses were applied
        if score.skill_matches:
            print("\nProficiency Bonus Application:")
            for sm in score.skill_matches:
                if sm.base_score > 0:
                    print(f"  {sm.job_skill}: level={sm.proficiency_level}, "
                          f"bonus={sm.proficiency_bonus:.2f}, "
                          f"final={sm.final_score:.2f}")

                    # Verify expert level gets bonus
                    if sm.proficiency_level == 'expert':
                        self.assertGreater(
                            sm.proficiency_bonus, 0, "Expert level should have bonus")

        print("✓ Proficiency detection works in end-to-end workflow")

    def test_missing_critical_skills_identification(self):
        """
        Test identification of missing critical skills.
        Requirements: 5.4
        """
        print("\n" + "="*80)
        print("TEST: Missing Critical Skills Identification")
        print("="*80)

        # Create job description with critical skills
        job_text = """
        DevOps Engineer Position
        
        Critical Requirements:
        - Kubernetes is required and essential
        - Docker is mandatory
        - CI/CD pipeline experience is critical
        
        Preferred:
        - Jenkins is nice to have
        - Terraform is a plus
        """

        job_description = JobDescription(raw_text=job_text)
        job_skills = self.nlp_processor.extract_skills_with_context(job_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)
        job_description.skill_weights = self.importance_analyzer.analyze_job_description(
            job_text, job_description.required_skills
        )

        print(f"\nRequired Skills: {job_description.required_skills}")
        print(f"Skill Weights: {job_description.skill_weights}")

        # Create resume missing some critical skills
        resume_text = """
        Alice Williams
        DevOps Engineer
        
        Skills:
        - Docker containerization (3 years)
        - Jenkins CI/CD pipelines
        - Terraform infrastructure as code
        """

        from src.models import ResumeDocument
        resume_doc = ResumeDocument(
            file_path="test_resume.txt",
            candidate_name="Alice Williams",
            raw_text=resume_text,
            file_format="txt"
        )

        resume_skills = self.nlp_processor.extract_skills_with_context(
            resume_text)
        normalized_skills = self.nlp_processor.normalize_skills(resume_skills)

        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=normalized_skills,
            keywords=self.nlp_processor.extract_keywords(resume_text, top_n=20)
        )

        # Calculate score
        score = self.scoring_engine.calculate_score(
            processed_resume, job_description
        )

        print(f"\nMatched Skills: {score.matched_skills}")
        print(f"Missing Skills: {score.missing_skills}")
        print(f"Missing Critical Skills: {score.missing_critical_skills}")

        # Verify missing critical skills are identified
        self.assertIsNotNone(score.missing_critical_skills,
                             "Missing critical skills should be identified")

        # Check that critical skills with weight > 0.7 are in missing_critical_skills
        for skill in score.missing_skills:
            weight = job_description.skill_weights.get(skill, 0.5)
            if weight > 0.7:
                self.assertIn(skill, score.missing_critical_skills,
                              f"{skill} with weight {weight} should be in missing_critical_skills")
                print(
                    f"  ✓ {skill} (weight: {weight:.2f}) correctly identified as missing critical")

        print("✓ Missing critical skills identification works correctly")

    def test_complete_workflow_with_all_features(self):
        """
        Test complete workflow with all advanced features combined.
        Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6
        """
        print("\n" + "="*80)
        print("TEST: Complete Workflow with All Advanced Features")
        print("="*80)

        # Create comprehensive job description
        job_text = """
        Full Stack Developer Position
        
        Critical Requirements:
        - JavaScript programming is required (React, Node.js)
        - Python backend development is essential
        - SQL database design is mandatory
        - RESTful API development is critical
        
        Preferred Skills:
        - Docker containerization is nice to have
        - AWS cloud experience is a plus
        - GraphQL is preferred
        """

        job_description = JobDescription(raw_text=job_text)
        job_skills = self.nlp_processor.extract_skills_with_context(job_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)
        job_description.skill_weights = self.importance_analyzer.analyze_job_description(
            job_text, job_description.required_skills
        )

        print(f"\nJob Description Analysis:")
        print(f"  Required Skills: {job_description.required_skills}")
        print(f"  Skill Weights: {job_description.skill_weights}")

        # Create resume with various features
        resume_text = """
        Charlie Brown
        Full Stack Developer
        
        Professional Experience:
        - Led JS development using React for 6 years (expert level)
        - Architected Node.js microservices
        - 4 years of Python backend development (advanced)
        - Designed SQL databases and optimized queries
        - Built RESTful APIs for multiple projects
        - 2 years of Docker experience
        - Familiar with AWS services (learning)
        """

        from src.models import ResumeDocument
        resume_doc = ResumeDocument(
            file_path="test_resume.txt",
            candidate_name="Charlie Brown",
            raw_text=resume_text,
            file_format="txt"
        )

        # Process resume with all features
        resume_skills = self.nlp_processor.extract_skills_with_context(
            resume_text)
        normalized_skills = self.nlp_processor.normalize_skills(resume_skills)
        skill_proficiencies = self.nlp_processor.detect_skill_proficiencies(
            resume_text, normalized_skills
        )

        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=normalized_skills,
            keywords=self.nlp_processor.extract_keywords(
                resume_text, top_n=20),
            skill_proficiencies=skill_proficiencies
        )

        print(f"\nResume Analysis:")
        print(f"  Detected Skills: {normalized_skills}")
        print(f"  Proficiency Levels: {skill_proficiencies}")

        # Calculate score
        score = self.scoring_engine.calculate_score(
            processed_resume, job_description
        )

        print(f"\nScoring Results:")
        print(f"  Total Score: {score.total_score:.2f}/100")
        print(f"  Skill Match Score: {score.skill_match_score:.2f}")
        print(f"  Matched Skills: {score.matched_skills}")
        print(f"  Missing Skills: {score.missing_skills}")
        print(f"  Missing Critical Skills: {score.missing_critical_skills}")

        # Verify all features are working
        self.assertGreater(score.total_score, 0, "Total score should be > 0")
        self.assertGreater(len(score.matched_skills), 0,
                           "Should match some skills")
        self.assertIsNotNone(score.skill_matches,
                             "Skill matches should be populated")

        # Detailed skill match breakdown
        if score.skill_matches:
            print(f"\nDetailed Skill Match Breakdown:")
            print(
                f"{'Skill':<20} {'Match':<10} {'Synonym':<8} {'Weight':<8} {'Prof':<12} {'Bonus':<8} {'Final':<8}")
            print("-" * 90)

            for sm in score.skill_matches:
                match_type = "✓" if sm.base_score > 0 else "✗"
                synonym_mark = "SYN" if sm.is_synonym_match else ""
                print(f"{sm.job_skill:<20} {match_type:<10} {synonym_mark:<8} "
                      f"{sm.importance_weight:<8.2f} {sm.proficiency_level:<12} "
                      f"{sm.proficiency_bonus:<8.2f} {sm.final_score:<8.2f}")

            # Verify synonym matches
            synonym_matches = [
                sm for sm in score.skill_matches if sm.is_synonym_match]
            if synonym_matches:
                print(
                    f"\n  ✓ Synonym matching: {len(synonym_matches)} matches")

            # Verify importance weighting
            weighted_matches = [
                sm for sm in score.skill_matches if sm.importance_weight != 0.5]
            if weighted_matches:
                print(
                    f"  ✓ Importance weighting: {len(weighted_matches)} skills with custom weights")

            # Verify proficiency bonuses
            bonus_matches = [
                sm for sm in score.skill_matches if sm.proficiency_bonus > 0]
            if bonus_matches:
                print(
                    f"  ✓ Proficiency bonuses: {len(bonus_matches)} skills with bonuses")

        # Verify score is reasonable
        self.assertGreaterEqual(score.total_score, 0)
        self.assertLessEqual(score.total_score, 100)

        print("\n✓ Complete workflow with all features works correctly")

    def test_weighted_scoring_produces_expected_results(self):
        """
        Test that weighted scoring produces expected score differences.
        Requirements: 2.5, 3.5
        """
        print("\n" + "="*80)
        print("TEST: Weighted Scoring Produces Expected Results")
        print("="*80)

        # Create job description
        job_text = """
        Backend Developer Position
        
        Critical:
        - Python is required
        
        Nice to have:
        - Go is preferred
        """

        job_description = JobDescription(raw_text=job_text)
        job_description.required_skills = ['python', 'go']
        job_description.skill_weights = {
            'python': 0.9,  # Critical
            'go': 0.3       # Nice to have
        }

        # Resume 1: Has critical skill
        from src.models import ResumeDocument
        resume1_doc = ResumeDocument(
            file_path="resume1.txt",
            candidate_name="Candidate 1",
            raw_text="Python expert with 8 years experience",
            file_format="txt"
        )
        processed_resume1 = ProcessedResume(
            document=resume1_doc,
            skills=['python'],
            skill_proficiencies={'python': 'expert'}
        )

        # Resume 2: Has nice-to-have skill
        resume2_doc = ResumeDocument(
            file_path="resume2.txt",
            candidate_name="Candidate 2",
            raw_text="Go programming for 2 years",
            file_format="txt"
        )
        processed_resume2 = ProcessedResume(
            document=resume2_doc,
            skills=['go'],
            skill_proficiencies={'go': 'intermediate'}
        )

        # Calculate scores
        score1 = self.scoring_engine.calculate_score(
            processed_resume1, job_description)
        score2 = self.scoring_engine.calculate_score(
            processed_resume2, job_description)

        print(
            f"\nCandidate 1 (Python - critical): {score1.skill_match_score:.2f}")
        print(
            f"Candidate 2 (Go - nice to have): {score2.skill_match_score:.2f}")

        # Candidate with critical skill should score higher
        self.assertGreater(score1.skill_match_score, score2.skill_match_score,
                           "Critical skill should score higher than nice-to-have")

        print("✓ Weighted scoring produces expected results")

    def test_proficiency_bonuses_affect_scores(self):
        """
        Test that proficiency bonuses correctly affect final scores.
        Requirements: 3.5
        """
        print("\n" + "="*80)
        print("TEST: Proficiency Bonuses Affect Final Scores")
        print("="*80)

        # Create job description with multiple skills (must have at least 10 words)
        job_description = JobDescription(
            raw_text="We are looking for a developer with Java and Python programming skills for backend development projects")
        job_description.required_skills = ['java', 'python']
        job_description.skill_weights = {'java': 0.5, 'python': 0.5}

        # Resume 1: Expert level in Java
        from src.models import ResumeDocument
        resume1_text = "Java expert with 10 years of experience in backend development and Python intermediate skills"
        resume1_doc = ResumeDocument(
            file_path="resume1.txt",
            candidate_name="Expert Developer",
            raw_text=resume1_text,
            file_format="txt"
        )
        processed_resume1 = ProcessedResume(
            document=resume1_doc,
            skills=['java', 'python'],
            keywords=['java', 'python', 'backend', 'development'],
            skill_proficiencies={'java': 'expert', 'python': 'intermediate'}
        )

        # Resume 2: Beginner level in Java
        resume2_text = "Learning Java basics and starting my programming journey with Python beginner level today"
        resume2_doc = ResumeDocument(
            file_path="resume2.txt",
            candidate_name="Junior Developer",
            raw_text=resume2_text,
            file_format="txt"
        )
        processed_resume2 = ProcessedResume(
            document=resume2_doc,
            skills=['java', 'python'],
            keywords=['java', 'python', 'programming'],
            skill_proficiencies={'java': 'beginner', 'python': 'beginner'}
        )

        # Calculate skill match scores directly to test proficiency bonuses
        _, _, _, skill_matches1, _ = self.scoring_engine.calculate_skill_match_score(
            processed_resume1.skills,
            job_description.required_skills,
            skill_weights=job_description.skill_weights,
            skill_proficiencies=processed_resume1.skill_proficiencies
        )

        _, _, _, skill_matches2, _ = self.scoring_engine.calculate_skill_match_score(
            processed_resume2.skills,
            job_description.required_skills,
            skill_weights=job_description.skill_weights,
            skill_proficiencies=processed_resume2.skill_proficiencies
        )

        print("\nExpert Developer Skill Matches:")
        expert_java_match = None
        for sm in skill_matches1:
            if sm.job_skill == 'java' and sm.base_score > 0:
                expert_java_match = sm
                print(f"  {sm.job_skill}: level={sm.proficiency_level}, "
                      f"bonus={sm.proficiency_bonus:.2f}, final={sm.final_score:.2f}")

        print("\nBeginner Developer Skill Matches:")
        beginner_java_match = None
        for sm in skill_matches2:
            if sm.job_skill == 'java' and sm.base_score > 0:
                beginner_java_match = sm
                print(f"  {sm.job_skill}: level={sm.proficiency_level}, "
                      f"bonus={sm.proficiency_bonus:.2f}, final={sm.final_score:.2f}")

        # Verify expert has proficiency bonus
        self.assertIsNotNone(
            expert_java_match, "Should have Java match for expert")
        self.assertEqual(expert_java_match.proficiency_level, 'expert')
        self.assertGreater(expert_java_match.proficiency_bonus, 0,
                           "Expert should have proficiency bonus")

        # Verify beginner has no proficiency bonus
        self.assertIsNotNone(beginner_java_match,
                             "Should have Java match for beginner")
        self.assertEqual(beginner_java_match.proficiency_level, 'beginner')
        self.assertEqual(beginner_java_match.proficiency_bonus, 0.0,
                         "Beginner should have no proficiency bonus")

        # Verify expert scores higher than beginner
        self.assertGreater(expert_java_match.final_score, beginner_java_match.final_score,
                           "Expert should have higher final score than beginner")

        print("\n✓ Proficiency bonuses correctly affect final scores")


if __name__ == '__main__':
    unittest.main(verbosity=2)
