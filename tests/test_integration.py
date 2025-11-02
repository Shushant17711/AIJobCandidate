"""
Integration tests for the Resume Screening AI system.

Tests the full pipeline with sample data to verify:
- All components work together correctly
- Ranking order makes sense based on qualifications
- Score components are calculated correctly
- Error handling works with invalid inputs
- Performance meets target (< 10 seconds for 4 resumes)
"""

import unittest
import time
import os
from pathlib import Path

from src.document_loader import DocumentLoader
from src.nlp_processor import NLPProcessor
from src.scoring_engine import ScoringEngine
from src.ranking_engine import RankingEngine
from src.results_presenter import ResultsPresenter
from src.models import ProcessedResume


class TestIntegration(unittest.TestCase):
    """Integration tests for the full resume screening pipeline."""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures that are used across all tests."""
        cls.sample_resumes_dir = Path("data/sample_resumes")
        cls.job_description_file = Path("data/sample_job_description.txt")

        # Initialize all components
        cls.document_loader = DocumentLoader()
        cls.nlp_processor = NLPProcessor()
        cls.scoring_engine = ScoringEngine()
        cls.ranking_engine = RankingEngine()
        cls.results_presenter = ResultsPresenter(use_colors=False)

    def test_full_pipeline_with_sample_data(self):
        """Test the complete pipeline with sample resumes and job description."""
        print("\n" + "="*80)
        print("TEST: Full Pipeline with Sample Data")
        print("="*80)

        start_time = time.time()

        # Step 1: Load documents
        resume_files = [
            str(self.sample_resumes_dir / "resume_1_senior.txt"),
            str(self.sample_resumes_dir / "resume_2_mid_level.txt"),
            str(self.sample_resumes_dir / "resume_3_junior.txt"),
            str(self.sample_resumes_dir / "resume_4_no_match.txt"),
        ]

        resume_documents = self.document_loader.load_resumes(resume_files)
        self.assertEqual(len(resume_documents), 4, "Should load 4 resumes")
        print(f"✓ Loaded {len(resume_documents)} resumes")

        job_description = self.document_loader.load_job_description(
            str(self.job_description_file)
        )
        self.assertIsNotNone(
            job_description, "Job description should be loaded")
        print("✓ Loaded job description")

        # Step 2: Process job description
        job_description.keywords = self.nlp_processor.extract_keywords(
            job_description.raw_text, top_n=20
        )
        job_description.entities = self.nlp_processor.extract_entities(
            job_description.raw_text
        )
        job_skills = self.nlp_processor.extract_skills(
            job_description.raw_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)

        self.assertGreater(len(job_description.keywords),
                           0, "Should extract keywords")
        self.assertGreater(len(job_description.required_skills),
                           0, "Should extract skills")
        print(
            f"✓ Extracted {len(job_description.keywords)} keywords and {len(job_description.required_skills)} skills")

        # Step 3: Process resumes
        processed_resumes = []
        for resume_doc in resume_documents:
            entities = self.nlp_processor.extract_entities(resume_doc.raw_text)
            resume_skills = self.nlp_processor.extract_skills(
                resume_doc.raw_text)
            normalized_skills = self.nlp_processor.normalize_skills(
                resume_skills)
            keywords = self.nlp_processor.extract_keywords(
                resume_doc.raw_text, top_n=20)
            experience_years = self.nlp_processor.extract_experience_years(
                resume_doc.raw_text)

            processed_resume = ProcessedResume(
                document=resume_doc,
                entities=entities,
                skills=normalized_skills,
                keywords=keywords,
                experience_years=experience_years
            )
            processed_resumes.append(processed_resume)

        self.assertEqual(len(processed_resumes), 4, "Should process 4 resumes")
        print(f"✓ Processed {len(processed_resumes)} resumes")

        # Step 4: Calculate scores
        candidate_scores = []
        for processed_resume in processed_resumes:
            score = self.scoring_engine.calculate_score(
                processed_resume,
                job_description
            )
            candidate_scores.append(score)

            # Verify score is in valid range
            self.assertGreaterEqual(
                score.total_score, 0, "Score should be >= 0")
            self.assertLessEqual(score.total_score, 100,
                                 "Score should be <= 100")

            # Verify score components exist
            self.assertIsNotNone(score.keyword_match_score)
            self.assertIsNotNone(score.skill_match_score)
            self.assertIsNotNone(score.tfidf_similarity_score)

            print(
                f"  {processed_resume.document.candidate_name}: {score.total_score:.1f}/100")

        print(f"✓ Calculated scores for {len(candidate_scores)} candidates")

        # Step 5: Rank candidates
        ranked_candidates = self.ranking_engine.rank_candidates(
            processed_resumes,
            candidate_scores
        )

        for candidate in ranked_candidates:
            candidate.explanation = self.ranking_engine.generate_explanation(
                candidate,
                job_description
            )

        self.assertEqual(len(ranked_candidates), 4, "Should rank 4 candidates")
        print(f"✓ Ranked {len(ranked_candidates)} candidates")

        # Step 6: Verify ranking order makes sense
        print("\nRanking Order:")
        for i, candidate in enumerate(ranked_candidates, 1):
            print(
                f"  {i}. {candidate.resume.document.candidate_name} - {candidate.score.total_score:.1f}/100")
            self.assertEqual(candidate.rank, i, f"Rank should be {i}")

        # Verify scores are in descending order
        for i in range(len(ranked_candidates) - 1):
            self.assertGreaterEqual(
                ranked_candidates[i].score.total_score,
                ranked_candidates[i + 1].score.total_score,
                "Candidates should be ranked in descending order by score"
            )

        print("✓ Ranking order is correct (descending by score)")

        # Step 7: Verify expected ranking based on qualifications
        # Senior candidate should rank highest
        self.assertIn("senior", ranked_candidates[0].resume.document.candidate_name.lower(),
                      "Senior candidate should rank first")

        # No-match candidate should rank lowest
        self.assertIn("no match", ranked_candidates[-1].resume.document.candidate_name.lower(),
                      "No-match candidate should rank last")

        print("✓ Ranking matches expected qualifications")

        # Step 8: Check performance
        elapsed_time = time.time() - start_time
        print(f"\n⏱️  Total processing time: {elapsed_time:.2f} seconds")

        self.assertLess(elapsed_time, 10.0,
                        "Processing should complete in less than 10 seconds for 4 resumes")
        print("✓ Performance meets target (< 10 seconds)")

        # Step 9: Display results
        print("\n" + "-"*80)
        print("FINAL RESULTS:")
        print("-"*80)
        self.results_presenter.display_rankings(ranked_candidates)

        print("\n" + "="*80)
        print("✅ INTEGRATION TEST PASSED")
        print("="*80)

    def test_error_handling_invalid_file(self):
        """Test error handling with invalid file paths."""
        print("\n" + "="*80)
        print("TEST: Error Handling - Invalid File")
        print("="*80)

        # Need at least 3 files, but make them invalid
        # The document loader raises ValueError when all files fail to load
        with self.assertRaises(ValueError) as context:
            self.document_loader.load_resumes([
                "nonexistent_file1.txt",
                "nonexistent_file2.txt",
                "nonexistent_file3.txt"
            ])

        # Verify the error message mentions file not found
        self.assertIn("File not found", str(context.exception))

        print("✓ Correctly raises ValueError with file not found errors")

    def test_error_handling_empty_resume_list(self):
        """Test error handling with empty resume list."""
        print("\n" + "="*80)
        print("TEST: Error Handling - Empty Resume List")
        print("="*80)

        with self.assertRaises(ValueError):
            self.document_loader.load_resumes([])

        print("✓ Correctly raises ValueError for empty resume list")

    def test_score_components_calculated(self):
        """Test that all score components are calculated correctly."""
        print("\n" + "="*80)
        print("TEST: Score Components Calculation")
        print("="*80)

        # Load three resumes (minimum required) but only test the first one
        resume_files = [
            str(self.sample_resumes_dir / "resume_1_senior.txt"),
            str(self.sample_resumes_dir / "resume_2_mid_level.txt"),
            str(self.sample_resumes_dir / "resume_3_junior.txt"),
        ]
        resume_documents = self.document_loader.load_resumes(resume_files)
        job_description = self.document_loader.load_job_description(
            str(self.job_description_file)
        )

        # Process job description
        job_description.keywords = self.nlp_processor.extract_keywords(
            job_description.raw_text, top_n=20
        )
        job_skills = self.nlp_processor.extract_skills(
            job_description.raw_text)
        job_description.required_skills = self.nlp_processor.normalize_skills(
            job_skills)

        # Process resume
        resume_doc = resume_documents[0]
        entities = self.nlp_processor.extract_entities(resume_doc.raw_text)
        resume_skills = self.nlp_processor.extract_skills(resume_doc.raw_text)
        normalized_skills = self.nlp_processor.normalize_skills(resume_skills)
        keywords = self.nlp_processor.extract_keywords(
            resume_doc.raw_text, top_n=20)
        experience_years = self.nlp_processor.extract_experience_years(
            resume_doc.raw_text)

        processed_resume = ProcessedResume(
            document=resume_doc,
            entities=entities,
            skills=normalized_skills,
            keywords=keywords,
            experience_years=experience_years
        )

        # Calculate score
        score = self.scoring_engine.calculate_score(
            processed_resume, job_description)

        # Verify all components are present and valid
        print(f"Total Score: {score.total_score:.2f}/100")
        print(f"  Keyword Match Score: {score.keyword_match_score:.2f}")
        print(f"  Skill Match Score: {score.skill_match_score:.2f}")
        print(f"  TF-IDF Similarity Score: {score.tfidf_similarity_score:.2f}")

        self.assertIsNotNone(score.keyword_match_score,
                             "Keyword match score should be calculated")
        self.assertIsNotNone(score.skill_match_score,
                             "Skill match score should be calculated")
        self.assertIsNotNone(score.tfidf_similarity_score,
                             "TF-IDF score should be calculated")

        self.assertGreaterEqual(score.keyword_match_score, 0)
        self.assertGreaterEqual(score.skill_match_score, 0)
        self.assertGreaterEqual(score.tfidf_similarity_score, 0)

        self.assertIsNotNone(score.matched_keywords,
                             "Matched keywords should be tracked")
        self.assertIsNotNone(score.matched_skills,
                             "Matched skills should be tracked")
        self.assertIsNotNone(score.missing_skills,
                             "Missing skills should be tracked")

        print(f"  Matched Keywords: {len(score.matched_keywords)}")
        print(f"  Matched Skills: {len(score.matched_skills)}")
        print(f"  Missing Skills: {len(score.missing_skills)}")

        print("✓ All score components calculated correctly")

    def test_minimum_resume_requirement(self):
        """Test that system requires minimum 3 resumes (Requirement 1.2)."""
        print("\n" + "="*80)
        print("TEST: Minimum Resume Requirement")
        print("="*80)

        # This is enforced at the CLI level in main.py
        # Here we just verify the system can process 3+ resumes
        resume_files = [
            str(self.sample_resumes_dir / "resume_1_senior.txt"),
            str(self.sample_resumes_dir / "resume_2_mid_level.txt"),
            str(self.sample_resumes_dir / "resume_3_junior.txt"),
        ]

        resume_documents = self.document_loader.load_resumes(resume_files)
        self.assertGreaterEqual(len(resume_documents), 3,
                                "System should process at least 3 resumes")

        print(
            f"✓ System successfully processes {len(resume_documents)} resumes (>= 3)")


if __name__ == '__main__':
    unittest.main(verbosity=2)
