# Requirements Document

## Introduction

The Resume Screening AI system analyzes candidate resumes in text format and ranks them based on their relevance to a given job description. The system uses natural language processing and machine learning to extract key information from resumes and match them against job requirements, providing recruiters with a ranked list of the most suitable candidates.

## Glossary

- **Resume Screening System**: The AI-powered application that processes and ranks candidate resumes
- **Resume Document**: A text file containing a candidate's professional information, skills, and experience
- **Job Description**: A text document specifying the requirements, skills, and qualifications for a position
- **Candidate Score**: A numerical value (0-100) representing how well a candidate matches the job requirements
- **Ranking Engine**: The component that calculates candidate scores and orders candidates by relevance
- **NLP Processor**: The natural language processing component that extracts entities and keywords from text
- **Keyword Match**: A term or phrase from the job description that appears in a resume

## Requirements

### Requirement 1

**User Story:** As a recruiter, I want to upload multiple resumes and a job description, so that I can quickly identify the most qualified candidates without manually reviewing each resume.

#### Acceptance Criteria

1. WHEN the recruiter provides resume files and a job description, THE Resume Screening System SHALL accept text files in common formats (txt, pdf, docx)
2. THE Resume Screening System SHALL process a minimum of 3 resume documents in a single analysis session
3. WHEN file upload fails, THE Resume Screening System SHALL display an error message indicating which file failed and the reason
4. THE Resume Screening System SHALL validate that the job description contains at least 10 words before processing
5. WHEN all files are successfully uploaded, THE Resume Screening System SHALL confirm receipt and display the number of resumes ready for analysis

### Requirement 2

**User Story:** As a recruiter, I want the system to extract relevant skills and experience from resumes, so that candidates are evaluated based on meaningful qualifications rather than superficial matches.

#### Acceptance Criteria

1. THE NLP Processor SHALL extract named entities including skills, job titles, organizations, and education qualifications from each resume
2. THE NLP Processor SHALL identify technical skills, soft skills, and domain-specific terminology from resume text
3. WHEN processing a resume, THE NLP Processor SHALL normalize variations of the same skill (e.g., "JavaScript", "JS", "Javascript")
4. THE NLP Processor SHALL extract years of experience when explicitly mentioned in the resume
5. WHEN entity extraction completes, THE Resume Screening System SHALL store extracted information for each candidate

### Requirement 3

**User Story:** As a recruiter, I want resumes to be scored based on job description keywords and requirements, so that I can see which candidates best match the position.

#### Acceptance Criteria

1. THE Ranking Engine SHALL calculate a Candidate Score between 0 and 100 for each resume based on job description matching
2. WHEN calculating scores, THE Ranking Engine SHALL weight exact keyword matches higher than partial matches
3. THE Ranking Engine SHALL consider skill matches, experience level matches, and education matches in the scoring algorithm
4. WHEN a resume contains required qualifications specified in the job description, THE Ranking Engine SHALL apply a bonus to the Candidate Score
5. THE Ranking Engine SHALL complete scoring for all resumes within 10 seconds for a batch of 4 resumes

### Requirement 4

**User Story:** As a recruiter, I want to see a ranked list of candidates with their scores, so that I can prioritize which resumes to review in detail.

#### Acceptance Criteria

1. THE Resume Screening System SHALL display candidates in descending order by Candidate Score
2. WHEN displaying results, THE Resume Screening System SHALL show the candidate name, score, and top 5 matching keywords for each resume
3. THE Resume Screening System SHALL highlight which required qualifications each candidate possesses
4. WHEN a user clicks on a candidate, THE Resume Screening System SHALL display the full extracted information and matching details
5. THE Resume Screening System SHALL allow exporting the ranked results to a CSV file

### Requirement 5

**User Story:** As a recruiter, I want the system to provide explanations for candidate rankings, so that I can understand why certain candidates scored higher and make informed decisions.

#### Acceptance Criteria

1. WHEN displaying a candidate's score, THE Resume Screening System SHALL show a breakdown of score components (skills match, experience match, education match)
2. THE Resume Screening System SHALL display which specific keywords from the job description were found in each resume
3. THE Resume Screening System SHALL indicate which required qualifications are missing from each candidate's resume
4. WHEN comparing two candidates, THE Resume Screening System SHALL highlight the key differences in their qualifications
5. THE Resume Screening System SHALL provide a confidence level (low, medium, high) for each candidate ranking
