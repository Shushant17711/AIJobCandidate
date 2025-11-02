# Implementation Plan

- [x] 1. Create SynonymManager component





  - Implement SynonymManager class with bidirectional synonym lookup
  - Create data structure for efficient O(1) synonym resolution
  - Add methods: get_primary_skill(), get_all_synonyms(), are_synonyms()
  - Implement configuration loading from JSON file
  - Add hot-reload capability for synonym configuration updates
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 4.1, 4.2, 4.4_

- [x] 1.1 Write unit tests for SynonymManager


  - Test bidirectional synonym lookup functionality
  - Test primary skill resolution with various inputs
  - Test synonym group addition and updates
  - Test configuration reload without system restart
  - Test error handling for invalid JSON and missing files
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 2. Create synonym configuration file





  - Create data/synonyms.json with initial synonym groups
  - Add 50+ common skill synonym groups covering programming languages, frameworks, tools
  - Include bidirectional mappings (e.g., JS ↔ JavaScript, K8s ↔ Kubernetes)
  - Document JSON schema and structure
  - _Requirements: 1.3, 4.1_

- [x] 3. Create ImportanceWeightAnalyzer component








  - Implement ImportanceWeightAnalyzer class for job description analysis
  - Add analyze_job_description() method to extract skills and assign weights
  - Implement detect_importance_indicators() for context-aware weight detection
  - Create pattern matching for critical indicators (required, must have, essential, critical)
  - Create pattern matching for preferred indicators (preferred, nice to have, bonus)
  - Implement context extraction (±50 characters around skill mentions)
  - Add get_default_weights() method with fallback to 0.5
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.6_

- [x] 3.1 Write unit tests for ImportanceWeightAnalyzer


  - Test critical indicator detection with various phrasings
  - Test preferred indicator detection
  - Test default weight assignment for skills without indicators
  - Test handling of multiple skill mentions with different indicators
  - Test context extraction accuracy
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.6_

- [x] 4. Create default weights configuration file





  - Create data/default_weights.json with common skill weights
  - Assign sensible default weights for 100+ common skills
  - Organize by skill category (languages, frameworks, tools, soft skills)
  - Document weight ranges and their meanings
  - _Requirements: 2.6, 4.1, 4.2_

- [x] 5. Create ProficiencyDetector component








  - Implement ProficiencyDetector class for skill proficiency analysis
  - Add detect_proficiency() method to analyze resume context for proficiency indicators
  - Implement detect_from_years() to infer proficiency from years of experience (0-1: beginner, 2-4: intermediate, 5+: expert)
  - Implement detect_from_context() to find explicit proficiency keywords (expert, advanced, proficient, intermediate, beginner, basic)
  - Add action verb analysis for implicit proficiency (led, architected → expert; assisted, learned → beginner)
  - Implement get_proficiency_bonus() to return multiplier (expert: 1.2, intermediate: 1.0, beginner: 1.0)
  - Use context window of ±100 characters for analysis
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.6_

- [x] 5.1 Write unit tests for ProficiencyDetector


  - Test explicit proficiency keyword detection
  - Test years-based proficiency inference
  - Test action verb analysis for implicit proficiency
  - Test default proficiency assignment (intermediate)
  - Test proficiency bonus calculation
  - Test handling of conflicting indicators
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.6_

- [x] 6. Enhance data models









  - Add SkillMatch dataclass with fields: job_skill, resume_skill, is_synonym_match, base_score, importance_weight, proficiency_level, proficiency_bonus, final_score
  - Add skill_weights field to JobDescription model (Dict[str, float])
  - Add skill_proficiencies field to ProcessedResume model (Dict[str, str])
  - Add skill_matches field to CandidateScore model (List[SkillMatch])
  - Add missing_critical_skills field to CandidateScore model (List[str])
  - _Requirements: 2.1, 3.1, 5.1, 5.2, 5.3, 5.4_

- [x] 7. Integrate SynonymManager with ScoringEngine





  - Initialize SynonymManager in ScoringEngine.__init__()
  - Modify calculate_skill_match_score() to check for synonym matches using are_synonyms()
  - Treat synonym matches as equivalent to exact matches (same score)
  - Update matched_skills list to include synonym matches
  - Set is_synonym_match flag in SkillMatch objects
  - _Requirements: 1.1, 1.2, 1.4, 1.5_


- [x] 8. Integrate ImportanceWeightAnalyzer with job description processing




  - Initialize ImportanceWeightAnalyzer in NLPProcessor or main processing flow
  - Call analyze_job_description() after extracting skills from job description
  - Store skill_weights in JobDescription model
  - Pass skill_weights to ScoringEngine for weighted scoring
  - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5, 2.6_

- [x] 9. Integrate ProficiencyDetector with resume processing





  - Initialize ProficiencyDetector in NLPProcessor
  - Call detect_proficiency() for each skill found in resume
  - Store skill_proficiencies in ProcessedResume model
  - Pass proficiency data to ScoringEngine for bonus calculation
  - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

- [x] 10. Enhance ScoringEngine with weighted scoring




  - Modify calculate_skill_match_score() to accept skill_weights parameter
  - Multiply each skill match score by its importance weight
  - Calculate base_score before applying weight
  - Store both base_score and weighted score in SkillMatch objects
  - Update total skill score calculation to use weighted scores
  - _Requirements: 2.5, 5.3_

- [x] 11. Enhance ScoringEngine with proficiency bonuses





  - Modify calculate_skill_match_score() to accept skill_proficiencies parameter
  - Apply proficiency bonus multiplier to weighted skill scores
  - Store proficiency_level and proficiency_bonus in SkillMatch objects
  - Calculate final_score as: base_score * importance_weight * (1 + proficiency_bonus)
  - _Requirements: 3.5, 5.3_
-

- [x] 12. Implement missing critical skills detection




  - In calculate_skill_match_score(), identify skills with importance_weight > 0.7
  - Filter missing_skills to find those that are critical
  - Store in missing_critical_skills field of CandidateScore
  - _Requirements: 5.4_

- [x] 13. Create detailed skill match breakdown





  - Build List[SkillMatch] for all skill comparisons
  - Include both matched and missing skills in breakdown
  - Populate all fields: job_skill, resume_skill, is_synonym_match, base_score, importance_weight, proficiency_level, proficiency_bonus, final_score
  - Store in skill_matches field of CandidateScore
  - _Requirements: 5.1, 5.2, 5.3_
- [x] 14. Update API response format




- [ ] 14. Update API response format

  - Modify serializers.py to include new CandidateScore fields
  - Add skill_matches array to response with detailed match information
  - Add missing_critical_skills array to response
  - Ensure backward compatibility by making new fields optional
  - Update API response documentation
  - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 15. Create configuration management endpoints




  - Add GET /api/synonyms endpoint to retrieve current synonym mappings
  - Add PUT /api/synonyms endpoint to update synonym groups
  - Add GET /api/weights endpoint to retrieve default importance weights
  - Add PUT /api/weights endpoint to update default weights
  - Implement validation for configuration updates
  - Add authentication/authorization checks for update endpoints
  - _Requirements: 4.3, 4.5_

- [x] 15.1 Write API endpoint tests


  - Test GET /api/synonyms returns correct synonym data
  - Test PUT /api/synonyms updates configuration successfully
  - Test GET /api/weights returns default weights
  - Test PUT /api/weights updates weights successfully
  - Test validation errors for invalid configurations
  - Test authentication requirements for update endpoints
  - _Requirements: 4.3, 4.5_

- [x] 16. Add configuration validation



  - Implement JSON schema validation for synonyms.json
  - Implement JSON schema validation for default_weights.json
  - Add validation in SynonymManager._load_synonyms_database()
  - Add validation in ImportanceWeightAnalyzer configuration loading
  - Log validation errors with helpful messages
  - Provide fallback behavior for invalid configurations
  - _Requirements: 4.4_

- [x] 17. Create integration tests




  - Test end-to-end flow: job description → skill extraction → weight analysis → resume processing → proficiency detection → scoring
  - Test with job descriptions containing explicit importance indicators
  - Test with resumes containing proficiency indicators
  - Test synonym matching in complete workflow
  - Test weighted scoring produces expected results
  - Test proficiency bonuses affect final scores correctly
  - Verify missing critical skills are identified
  - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6_

- [x] 18. Update main processing pipeline





  - Modify src/main.py to use enhanced NLPProcessor with proficiency detection
  - Modify api/routes.py to use ImportanceWeightAnalyzer for job descriptions
  - Ensure all new components are initialized and used in screening workflow
  - Update error handling to cover new components
  - _Requirements: 1.1, 2.1, 3.1_

- [x] 19. Add logging and monitoring











  - Add logging for synonym matches (skill pairs matched)
  - Add logging for importance weights assigned to skills
  - Add logging for proficiency levels detected
  - Add logging for configuration reloads
  - Log performance metrics (processing time per component)
  - _Requirements: 4.3, 5.1, 5.2, 5.3_
