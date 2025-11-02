"""
Resume Screening AI - Main Application

This module provides the main entry point for the Resume Screening AI system.
It orchestrates the entire pipeline from document loading to results presentation.
"""

import argparse
import logging
import sys
import time
from pathlib import Path
from typing import List

from src.document_loader import DocumentLoader
from src.text_extractor import TextExtractor
from src.nlp_processor import NLPProcessor
from src.scoring_engine import ScoringEngine
from src.ranking_engine import RankingEngine
from src.results_presenter import ResultsPresenter
from src.models import ProcessedResume, JobDescription
from src.importance_weight_analyzer import ImportanceWeightAnalyzer


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


class ResumeScreeningPipeline:
    """
    Main pipeline for resume screening and ranking.

    Orchestrates all components to process resumes and generate rankings.
    """

    def __init__(self, use_colors: bool = True):
        """
        Initialize the pipeline with all required components.

        Args:
            use_colors: Whether to use colored output in results
        """
        logger.info("Initializing Resume Screening Pipeline...")

        try:
            self.document_loader = DocumentLoader()
            self.nlp_processor = NLPProcessor()
            self.importance_analyzer = ImportanceWeightAnalyzer()
            self.scoring_engine = ScoringEngine()
            self.ranking_engine = RankingEngine()
            self.results_presenter = ResultsPresenter(use_colors=use_colors)

            logger.info("✓ All components initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize pipeline: {str(e)}")
            raise

    def process_resumes(
        self,
        resume_files: List[str],
        job_description_file: str,
        output_csv: str = None
    ) -> None:
        """
        Process resumes and generate rankings.

        Args:
            resume_files: List of paths to resume files
            job_description_file: Path to job description file
            output_csv: Optional path to export results as CSV
        """
        start_time = time.time()

        try:
            # Step 1: Load documents
            print("\n" + "="*80)
            print("RESUME SCREENING AI - PROCESSING PIPELINE")
            print("="*80 + "\n")

            logger.info("Step 1/6: Loading documents...")
            print("📄 Loading documents...")

            resume_documents = self.document_loader.load_resumes(resume_files)
            logger.info(f"✓ Loaded {len(resume_documents)} resume(s)")
            print(f"  ✓ Loaded {len(resume_documents)} resume(s)")

            job_description = self.document_loader.load_job_description(
                job_description_file)
            logger.info("✓ Loaded job description")
            print(f"  ✓ Loaded job description\n")

            # Step 2: Process job description with NLP
            logger.info("Step 2/6: Processing job description...")
            print("🔍 Processing job description...")

            try:
                job_description.keywords = self.nlp_processor.extract_keywords(
                    job_description.raw_text, top_n=20
                )
                job_description.entities = self.nlp_processor.extract_entities(
                    job_description.raw_text
                )

                # Extract required skills from job description using enhanced extraction
                job_skills = self.nlp_processor.extract_skills_with_context(
                    job_description.raw_text)
                job_description.required_skills = self.nlp_processor.normalize_skills(
                    job_skills)

                # Analyze importance weights for skills
                try:
                    job_description.skill_weights = self.importance_analyzer.analyze_job_description(
                        job_description.raw_text,
                        job_description.required_skills
                    )
                    logger.info(
                        f"✓ Assigned importance weights to {len(job_description.skill_weights)} skills")
                    print(
                        f"  ✓ Assigned importance weights to {len(job_description.skill_weights)} skills")
                except Exception as e:
                    logger.warning(
                        f"Failed to analyze importance weights: {str(e)}. Using default weights.")
                    # Fallback to default weights (0.5 for all skills)
                    job_description.skill_weights = {
                        skill: 0.5 for skill in job_description.required_skills}
                    print(
                        f"  ⚠ Using default importance weights (analysis failed)")

                logger.info(
                    f"✓ Extracted {len(job_description.keywords)} keywords")
                logger.info(
                    f"✓ Extracted {len(job_description.required_skills)} required skills")
                print(
                    f"  ✓ Extracted {len(job_description.keywords)} keywords")
                print(
                    f"  ✓ Extracted {len(job_description.required_skills)} required skills\n")

            except Exception as e:
                logger.error(
                    f"Failed to process job description: {str(e)}")
                raise ValueError(
                    f"Job description processing failed: {str(e)}")

            # Step 3: Process resumes with NLP
            logger.info("Step 3/6: Processing resumes with NLP...")
            print("🧠 Processing resumes with NLP...")

            processed_resumes = []
            for i, resume_doc in enumerate(resume_documents, 1):
                print(
                    f"  Processing {i}/{len(resume_documents)}: {resume_doc.candidate_name}...", end=" ")

                try:
                    # Extract entities
                    entities = self.nlp_processor.extract_entities(
                        resume_doc.raw_text)

                    # Extract and normalize skills using enhanced extraction
                    resume_skills = self.nlp_processor.extract_skills_with_context(
                        resume_doc.raw_text)
                    normalized_skills = self.nlp_processor.normalize_skills(
                        resume_skills)

                    # Extract keywords
                    keywords = self.nlp_processor.extract_keywords(
                        resume_doc.raw_text, top_n=20)

                    # Extract experience years
                    experience_years = self.nlp_processor.extract_experience_years(
                        resume_doc.raw_text)

                    # Detect skill proficiencies with error handling
                    try:
                        skill_proficiencies = self.nlp_processor.detect_skill_proficiencies(
                            resume_doc.raw_text, normalized_skills)
                    except Exception as e:
                        logger.warning(
                            f"Failed to detect proficiencies for {resume_doc.candidate_name}: {str(e)}. Using defaults.")
                        # Fallback to default proficiency (intermediate) for all skills
                        skill_proficiencies = {
                            skill: 'intermediate' for skill in normalized_skills}

                    # Create processed resume
                    processed_resume = ProcessedResume(
                        document=resume_doc,
                        entities=entities,
                        skills=normalized_skills,
                        keywords=keywords,
                        experience_years=experience_years,
                        skill_proficiencies=skill_proficiencies
                    )

                    processed_resumes.append(processed_resume)
                    print("✓")
                    logger.info(
                        f"✓ Processed resume: {resume_doc.candidate_name}")

                except Exception as e:
                    print(f"✗ Error: {str(e)}")
                    logger.error(
                        f"Failed to process resume {resume_doc.candidate_name}: {str(e)}")
                    continue

            if not processed_resumes:
                raise ValueError("No resumes were successfully processed")

            print(
                f"  ✓ Successfully processed {len(processed_resumes)} resume(s)\n")

            # Step 4: Calculate scores
            logger.info("Step 4/6: Calculating candidate scores...")
            print("📊 Calculating candidate scores...")

            candidate_scores = []
            for processed_resume in processed_resumes:
                try:
                    score = self.scoring_engine.calculate_score(
                        processed_resume,
                        job_description
                    )
                    candidate_scores.append(score)
                    logger.info(
                        f"✓ Scored {processed_resume.document.candidate_name}: "
                        f"{score.total_score:.1f}/100"
                    )
                except Exception as e:
                    logger.error(
                        f"Failed to score {processed_resume.document.candidate_name}: {str(e)}"
                    )
                    raise

            print(
                f"  ✓ Calculated scores for {len(candidate_scores)} candidate(s)\n")

            # Step 5: Rank candidates
            logger.info("Step 5/6: Ranking candidates...")
            print("🏆 Ranking candidates...")

            ranked_candidates = self.ranking_engine.rank_candidates(
                processed_resumes,
                candidate_scores
            )

            # Generate explanations for each candidate
            for candidate in ranked_candidates:
                candidate.explanation = self.ranking_engine.generate_explanation(
                    candidate,
                    job_description
                )

            logger.info(f"✓ Ranked {len(ranked_candidates)} candidate(s)")
            print(f"  ✓ Ranked {len(ranked_candidates)} candidate(s)\n")

            # Step 6: Display results
            logger.info("Step 6/6: Presenting results...")
            print("📋 Presenting results...\n")

            self.results_presenter.display_rankings(ranked_candidates)

            # Export to CSV if requested
            if output_csv:
                logger.info(f"Exporting results to CSV: {output_csv}")
                self.results_presenter.export_to_csv(
                    ranked_candidates, output_csv)

            # Calculate and display processing time
            elapsed_time = time.time() - start_time
            print(f"⏱️  Total processing time: {elapsed_time:.2f} seconds")
            logger.info(
                f"Pipeline completed successfully in {elapsed_time:.2f} seconds")

            # Offer to show detailed candidate information
            self._interactive_details(ranked_candidates)

        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            print(f"\n❌ Error: {str(e)}")
            raise

    def _interactive_details(self, ranked_candidates: List) -> None:
        """
        Provide interactive option to view detailed candidate information.

        Args:
            ranked_candidates: List of ranked candidates
        """
        print("\n" + "-"*80)
        print("Would you like to view detailed information for any candidate?")
        print("Enter candidate rank number (1-{}), 'compare' to compare two candidates, or 'q' to quit:".format(
            len(ranked_candidates)
        ))

        while True:
            try:
                user_input = input("> ").strip().lower()

                if user_input == 'q' or user_input == 'quit':
                    break

                if user_input == 'compare':
                    self._compare_candidates_interactive(ranked_candidates)
                    continue

                try:
                    rank = int(user_input)
                    if 1 <= rank <= len(ranked_candidates):
                        candidate = ranked_candidates[rank - 1]
                        self.results_presenter.display_candidate_details(
                            candidate)
                    else:
                        print(
                            f"Please enter a number between 1 and {len(ranked_candidates)}")
                except ValueError:
                    print(
                        "Invalid input. Enter a rank number, 'compare', or 'q' to quit.")

            except (EOFError, KeyboardInterrupt):
                print("\n")
                break

    def _compare_candidates_interactive(self, ranked_candidates: List) -> None:
        """
        Interactive comparison of two candidates.

        Args:
            ranked_candidates: List of ranked candidates
        """
        print("\nEnter first candidate rank:")
        try:
            rank1 = int(input("> ").strip())
            print("Enter second candidate rank:")
            rank2 = int(input("> ").strip())

            if 1 <= rank1 <= len(ranked_candidates) and 1 <= rank2 <= len(ranked_candidates):
                candidate1 = ranked_candidates[rank1 - 1]
                candidate2 = ranked_candidates[rank2 - 1]

                comparison = self.ranking_engine.compare_candidates(
                    candidate1, candidate2)
                print("\n" + comparison + "\n")
            else:
                print(
                    f"Both ranks must be between 1 and {len(ranked_candidates)}")
        except (ValueError, EOFError, KeyboardInterrupt):
            print("Invalid input or cancelled.")


def parse_arguments():
    """
    Parse command-line arguments.

    Returns:
        Parsed arguments namespace
    """
    parser = argparse.ArgumentParser(
        description='Resume Screening AI - Rank candidates based on job requirements',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage with 3 resumes
  python -m src.main -r resume1.txt resume2.txt resume3.txt -j job_description.txt
  
  # With CSV export
  python -m src.main -r resume1.pdf resume2.pdf resume3.pdf -j job.txt -o results.csv
  
  # Disable colored output
  python -m src.main -r resume1.docx resume2.docx resume3.docx -j job.txt --no-color
        """
    )

    parser.add_argument(
        '-r', '--resumes',
        nargs='+',
        required=True,
        metavar='FILE',
        help='Paths to resume files (minimum 3 required, supports .txt, .pdf, .docx)'
    )

    parser.add_argument(
        '-j', '--job-description',
        required=True,
        metavar='FILE',
        help='Path to job description file (supports .txt, .pdf, .docx)'
    )

    parser.add_argument(
        '-o', '--output',
        metavar='FILE',
        help='Path to export results as CSV (optional)'
    )

    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )

    parser.add_argument(
        '--log-level',
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
        default='INFO',
        help='Set logging level (default: INFO)'
    )

    return parser.parse_args()


def main():
    """
    Main entry point for the Resume Screening AI application.
    """
    try:
        # Parse command-line arguments
        args = parse_arguments()

        # Set logging level
        logging.getLogger().setLevel(getattr(logging, args.log_level))

        # Validate that at least 3 resumes are provided
        if len(args.resumes) < 3:
            print("❌ Error: At least 3 resume files are required (Requirement 1.2)")
            print(f"   You provided {len(args.resumes)} file(s)")
            sys.exit(1)

        # Validate that all files exist
        missing_files = []
        for file_path in args.resumes + [args.job_description]:
            if not Path(file_path).exists():
                missing_files.append(file_path)

        if missing_files:
            print("❌ Error: The following files were not found:")
            for file_path in missing_files:
                print(f"   - {file_path}")
            sys.exit(1)

        # Initialize and run pipeline
        use_colors = not args.no_color
        pipeline = ResumeScreeningPipeline(use_colors=use_colors)

        pipeline.process_resumes(
            resume_files=args.resumes,
            job_description_file=args.job_description,
            output_csv=args.output
        )

        print("\n✅ Resume screening completed successfully!\n")

    except KeyboardInterrupt:
        print("\n\n⚠️  Process interrupted by user")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Application failed: {str(e)}", exc_info=True)
        print(f"\n❌ Application failed: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
