# Implementation Plan

- [x] 1. Set up project structure and dependencies





  - Create directory structure: `src/`, `data/`, `tests/`, `models/`
  - Create `requirements.txt` with spaCy, scikit-learn, PyPDF2, python-docx, pandas
  - Create `README.md` with setup instructions
  - Create `.gitignore` for Python projects
  - _Requirements: 1.1, 1.3_

- [x] 2. Implement data models and core types





  - Create `src/models.py` with dataclasses for ResumeDocument, ProcessedResume, JobDescription, CandidateScore, and RankedCandidate
  - Add type hints and validation for all model fields
  - _Requirements: 1.1, 1.2, 2.5, 3.1, 4.1_

- [x] 3. Implement text extraction component





  - [x] 3.1 Create `src/text_extractor.py` with TextExtractor class


    - Implement `extract_from_txt()` method for plain text files
    - Implement `extract_from_pdf()` using PyPDF2
    - Implement `extract_from_docx()` using python-docx
    - Implement `extract()` method with auto-detection based on file extension
    - Add text cleaning (remove extra whitespace, normalize line breaks)
    - _Requirements: 1.1, 1.3_


  - [x] 3.2 Write unit tests for text extraction

    - Create test files in `tests/test_text_extractor.py`
    - Test each file format with sample documents
    - Test error handling for corrupted files
    - _Requirements: 1.1, 1.3_

- [x] 4. Implement document loader component





  - [x] 4.1 Create `src/document_loader.py` with DocumentLoader class


    - Implement `validate_file()` to check file existence and format
    - Implement `load_resumes()` to load multiple resume files
    - Implement `load_job_description()` to load job description file
    - Add error handling for invalid files with descriptive messages
    - _Requirements: 1.1, 1.3, 1.4, 1.5_

  - [x] 4.2 Write unit tests for document loader





    - Test file validation with valid and invalid files
    - Test loading multiple resumes
    - Test error messages for failed loads
    - _Requirements: 1.1, 1.3_

- [x] 5. Create skill database and normalization utilities





  - Create `data/skills.json` with common technical skills and their variations (programming languages, frameworks, tools, soft skills)
  - Create `src/skill_normalizer.py` with skill normalization logic
  - Implement mapping of skill variations to canonical forms (e.g., "JS" → "JavaScript")
  - _Requirements: 2.3_

- [x] 6. Implement NLP processor component




  - [x] 6.1 Create `src/nlp_processor.py` with NLPProcessor class


    - Initialize spaCy model (en_core_web_md) in constructor
    - Implement `extract_entities()` to extract PERSON, ORG, GPE, DATE entities
    - Implement `extract_skills()` using pattern matching and skills database
    - Implement `normalize_skills()` using skill normalizer
    - Implement `extract_keywords()` to extract top N noun phrases and named entities
    - Add method to extract years of experience using regex patterns
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [x] 6.2 Write unit tests for NLP processor


    - Test entity extraction with sample text
    - Test skill extraction and normalization
    - Test keyword extraction
    - _Requirements: 2.1, 2.2, 2.3_

- [x] 7. Implement scoring engine component




  - [x] 7.1 Create `src/scoring_engine.py` with ScoringEngine class


    - Implement `calculate_keyword_match_score()` with exact and partial matching
    - Implement `calculate_skill_match_score()` comparing resume skills to required skills
    - Implement `calculate_tfidf_similarity()` using scikit-learn TfidfVectorizer and cosine similarity
    - Implement `calculate_score()` combining all score components with weights (0.4, 0.4, 0.2)
    - Add required qualifications bonus (+10 points if all required skills present)
    - Normalize final score to 0-100 range
    - Track matched keywords, matched skills, and missing skills
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

  - [x] 7.2 Write unit tests for scoring engine


    - Test keyword matching with known inputs
    - Test skill matching calculations
    - Test TF-IDF similarity
    - Test final score calculation and normalization
    - _Requirements: 3.1, 3.2, 3.3_

- [x] 8. Implement ranking engine component




  - [x] 8.1 Create `src/ranking_engine.py` with RankingEngine class


    - Implement `rank_candidates()` to sort by score descending and assign ranks
    - Implement `generate_explanation()` to create score breakdown and matched/missing items
    - Implement confidence level assignment based on score (high: >75, medium: 50-75, low: <50)
    - Implement `compare_candidates()` to highlight differences between two candidates
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.4, 5.5_

  - [x] 8.2 Write unit tests for ranking engine


    - Test ranking order with sample scored resumes
    - Test explanation generation
    - Test confidence level assignment
    - _Requirements: 4.1, 5.1, 5.5_

- [x] 9. Implement results presenter component




  - [x] 9.1 Create `src/results_presenter.py` with ResultsPresenter class


    - Implement `display_rankings()` to show formatted table with rank, name, score, and top 5 keywords
    - Implement `display_candidate_details()` to show full candidate information and explanation
    - Implement `export_to_csv()` to save results to CSV file with pandas
    - Add color formatting for console output (optional, using colorama)
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 5.1, 5.2, 5.3_

  - [x] 9.2 Write unit tests for results presenter


    - Test CSV export functionality
    - Test display formatting
    - _Requirements: 4.5_

- [x] 10. Create main application orchestrator





  - Create `src/main.py` with main application flow
  - Implement command-line interface 1using argparse for resume files and job description
  - Wire together all components: DocumentLoader → TextExtractor → NLPProcessor → ScoringEngine → RankingEngine → ResultsPresenter
  - Add error handling and logging throughout the pipeline
  - Add progress indicators for user feedback
  - _Requirements: 1.1, 1.5, 3.5, 4.1_

- [x] 11. Create sample data for demo





  - Create 3-4 sample resume text files in `data/sample_resumes/` with varying qualification levels
  - Create sample job description in `data/sample_job_description.txt` for a software engineer position
  - Ensure resumes have clear differences in skills and experience for demonstration
  - _Requirements: 1.2, 4.1_

- [x] 12. Create setup and installation script





  - Create `setup.py` or update `README.md` with installation steps
  - Add instructions for downloading spaCy model: `python -m spacy download en_core_web_md`
  - Create example usage commands
  - Add troubleshooting section for common issues
  - _Requirements: 1.1_

- [x] 13. Integration testing and demo validation





  - Run full pipeline with sample data
  - Verify ranking order makes sense based on qualifications
  - Verify all score components are calculated correctly
  - Test error handling with invalid inputs
  - Ensure performance meets target (< 10 seconds for 4 resumes)
  - _Requirements: 1.2, 3.5, 4.1, 4.2, 5.1_
