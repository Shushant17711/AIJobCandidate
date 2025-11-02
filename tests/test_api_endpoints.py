"""
Unit tests for API endpoints.
Tests file upload validation, session management, data serialization, and CSV generation.
"""

import pytest
import json
import time
import os
import io
from unittest.mock import Mock, patch, MagicMock
from werkzeug.datastructures import FileStorage
from api.app import create_app
from api.config import Config


class TestConfig(Config):
    """Test configuration."""
    TESTING = True
    UPLOAD_FOLDER = 'test_uploads'
    SESSION_MAX_AGE = 3600


@pytest.fixture
def app():
    """Create test application."""
    app = create_app(TestConfig)
    yield app
    # Cleanup test uploads after tests
    import shutil
    if os.path.exists(TestConfig.UPLOAD_FOLDER):
        shutil.rmtree(TestConfig.UPLOAD_FOLDER, ignore_errors=True)


@pytest.fixture
def client(app):
    """Create test client."""
    return app.test_client()


def create_test_file(filename, content='Test content', size_mb=None):
    """
    Helper function to create test file objects.

    Args:
        filename: Name of the file
        content: Content to put in the file
        size_mb: If specified, creates a file of this size in MB

    Returns:
        FileStorage object
    """
    if size_mb:
        # Create file of specific size
        content = 'x' * (size_mb * 1024 * 1024)

    return FileStorage(
        stream=io.BytesIO(content.encode('utf-8')),
        filename=filename,
        content_type='text/plain'
    )


class TestUploadEndpoint:
    """Tests for POST /api/upload endpoint - file upload validation."""

    def test_upload_missing_job_description(self, client):
        """Test upload with missing job description file."""
        data = {
            'resumes': [
                create_test_file('resume1.txt'),
                create_test_file('resume2.txt'),
                create_test_file('resume3.txt')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Job description file is required' in str(data)

    def test_upload_missing_resumes(self, client):
        """Test upload with missing resume files."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position with Python experience')
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Resume files are required' in str(data)

    def test_upload_invalid_job_description_extension(self, client):
        """Test upload with invalid job description file extension."""
        data = {
            'jobDescription': create_test_file('job.exe', 'Software engineer position'),
            'resumes': [
                create_test_file('resume1.txt'),
                create_test_file('resume2.txt'),
                create_test_file('resume3.txt')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'unsupported extension' in str(data).lower()

    def test_upload_invalid_resume_extension(self, client):
        """Test upload with invalid resume file extension."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position with Python experience'),
            'resumes': [
                create_test_file('resume1.txt'),
                create_test_file('resume2.exe'),
                create_test_file('resume3.txt')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'unsupported extension' in str(data).lower()

    def test_upload_file_too_large(self, client):
        """Test upload with file exceeding size limit."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position', size_mb=11),
            'resumes': [
                create_test_file('resume1.txt'),
                create_test_file('resume2.txt'),
                create_test_file('resume3.txt')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        # Flask catches this at the framework level with MAX_CONTENT_LENGTH
        # So we expect a 500 error from Flask, not our 400 validation error
        assert response.status_code == 500

    def test_upload_too_few_resumes(self, client):
        """Test upload with fewer than 3 resume files."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position with Python experience'),
            'resumes': [
                create_test_file('resume1.txt'),
                create_test_file('resume2.txt')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'at least 3' in str(data).lower()

    def test_upload_job_description_too_short(self, client):
        """Test upload with job description having too few words."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Short job'),
            'resumes': [
                create_test_file('resume1.txt'),
                create_test_file('resume2.txt'),
                create_test_file('resume3.txt')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'at least' in str(data).lower() and 'words' in str(data).lower()

    def test_upload_success(self, client, app):
        """Test successful file upload."""
        job_content = 'Software engineer position requiring Python Django REST API development experience'
        data = {
            'jobDescription': create_test_file('job.txt', job_content),
            'resumes': [
                create_test_file(
                    'resume1.txt', 'John Doe resume with Python experience'),
                create_test_file(
                    'resume2.txt', 'Jane Smith resume with Django skills'),
                create_test_file(
                    'resume3.txt', 'Bob Johnson resume with REST API knowledge')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert 'sessionId' in response_data
        assert 'jobDescriptionName' in response_data
        assert 'resumeCount' in response_data
        assert 'resumeNames' in response_data
        assert response_data['jobDescriptionName'] == 'job.txt'
        assert response_data['resumeCount'] == 3
        assert len(response_data['resumeNames']) == 3

        # Verify session was created
        with app.app_context():
            session = app.session_manager.get_session(
                response_data['sessionId'])
            assert session is not None
            assert session['status'] == 'uploaded'
            assert session['files']['job_description'] is not None
            assert len(session['files']['resumes']) == 3

    def test_upload_multiple_file_types(self, client):
        """Test upload with different valid file extensions."""
        job_content = 'Software engineer position requiring Python Django REST API development experience'
        data = {
            'jobDescription': create_test_file('job.txt', job_content),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.pdf', 'Resume content'),
                create_test_file('resume3.docx', 'Resume content')
            ]
        }

        response = client.post('/api/upload', data=data,
                               content_type='multipart/form-data')

        assert response.status_code == 200
        response_data = json.loads(response.data)
        assert response_data['resumeCount'] == 3


class TestSessionManagement:
    """Tests for session management functionality."""

    def test_create_session(self, app):
        """Test session creation."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            assert session_id is not None
            assert len(session_id) > 0

            session = app.session_manager.get_session(session_id)
            assert session is not None
            assert session['session_id'] == session_id
            assert session['status'] == 'created'
            assert session['progress'] == 0

    def test_get_nonexistent_session(self, app):
        """Test retrieving non-existent session."""
        with app.app_context():
            session = app.session_manager.get_session('nonexistent-id')
            assert session is None

    def test_update_session(self, app):
        """Test updating session data."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            success = app.session_manager.update_session(session_id, {
                'status': 'processing',
                'progress': 50
            })

            assert success is True

            session = app.session_manager.get_session(session_id)
            assert session['status'] == 'processing'
            assert session['progress'] == 50

    def test_store_files_in_session(self, app):
        """Test storing file paths in session."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            job_path = '/path/to/job.txt'
            resume_paths = ['/path/to/resume1.txt',
                            '/path/to/resume2.txt', '/path/to/resume3.txt']

            success = app.session_manager.store_files(
                session_id, job_path, resume_paths)
            assert success is True

            session = app.session_manager.get_session(session_id)
            assert session['files']['job_description'] == job_path
            assert session['files']['resumes'] == resume_paths
            assert session['total_count'] == 3

    def test_update_progress(self, app):
        """Test updating session progress."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            success = app.session_manager.update_progress(
                session_id,
                75,
                'Processing resumes',
                current_resume='resume1.txt',
                processed_count=2
            )

            assert success is True

            session = app.session_manager.get_session(session_id)
            assert session['progress'] == 75
            assert session['current_step'] == 'Processing resumes'
            assert session['current_resume'] == 'resume1.txt'
            assert session['processed_count'] == 2

    def test_set_results(self, app):
        """Test storing results in session."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            mock_results = [{'rank': 1, 'name': 'John Doe'}]
            success = app.session_manager.set_results(session_id, mock_results)

            assert success is True

            session = app.session_manager.get_session(session_id)
            assert session['status'] == 'completed'
            assert session['progress'] == 100
            assert session['results'] == mock_results

    def test_set_error(self, app):
        """Test marking session as failed."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            error_msg = 'Processing failed due to invalid file'
            success = app.session_manager.set_error(session_id, error_msg)

            assert success is True

            session = app.session_manager.get_session(session_id)
            assert session['status'] == 'error'
            assert session['error'] == error_msg

    def test_delete_session(self, app):
        """Test deleting a session."""
        with app.app_context():
            session_id = app.session_manager.create_session()

            # Verify session exists
            session = app.session_manager.get_session(session_id)
            assert session is not None

            # Delete session
            success = app.session_manager.delete_session(session_id)
            assert success is True

            # Verify session is gone
            session = app.session_manager.get_session(session_id)
            assert session is None


class TestDataSerialization:
    """Tests for data serialization utilities."""

    def test_serialize_candidate_score(self):
        """Test serialization of CandidateScore object."""
        from src.models import CandidateScore
        from api.serializers import serialize_candidate_score

        score = CandidateScore(
            total_score=85.5,
            keyword_match_score=80.0,
            skill_match_score=90.0,
            tfidf_similarity_score=86.0,
            matched_keywords=['python', 'django'],
            matched_skills=['python', 'rest api'],
            missing_skills=['kubernetes']
        )

        serialized = serialize_candidate_score(score)

        assert serialized['totalScore'] == 85.5
        assert serialized['keywordScore'] == 80.0
        assert serialized['skillScore'] == 90.0
        assert serialized['tfidfScore'] == 86.0
        assert serialized['matchedKeywords'] == ['python', 'django']
        assert serialized['matchedSkills'] == ['python', 'rest api']
        assert serialized['missingSkills'] == ['kubernetes']
        # New optional fields should not be present when not provided
        assert 'skillMatches' not in serialized
        assert 'missingCriticalSkills' not in serialized

    def test_serialize_candidate_score_with_skill_matches(self):
        """Test serialization of CandidateScore with skill matches."""
        from src.models import CandidateScore, SkillMatch
        from api.serializers import serialize_candidate_score

        skill_matches = [
            SkillMatch(
                job_skill='Python',
                resume_skill='Python',
                is_synonym_match=False,
                base_score=1.0,
                importance_weight=0.8,
                proficiency_level='expert',
                proficiency_bonus=0.2,
                final_score=0.96
            ),
            SkillMatch(
                job_skill='JavaScript',
                resume_skill='JS',
                is_synonym_match=True,
                base_score=1.0,
                importance_weight=0.6,
                proficiency_level='intermediate',
                proficiency_bonus=0.0,
                final_score=0.6
            )
        ]

        score = CandidateScore(
            total_score=85.5,
            keyword_match_score=80.0,
            skill_match_score=90.0,
            tfidf_similarity_score=86.0,
            matched_keywords=['python', 'django'],
            matched_skills=['python', 'javascript'],
            missing_skills=['kubernetes'],
            skill_matches=skill_matches,
            missing_critical_skills=['AWS']
        )

        serialized = serialize_candidate_score(score)

        # Check basic fields
        assert serialized['totalScore'] == 85.5
        assert serialized['skillScore'] == 90.0

        # Check new fields are present
        assert 'skillMatches' in serialized
        assert 'missingCriticalSkills' in serialized

        # Check skill matches details
        assert len(serialized['skillMatches']) == 2

        first_match = serialized['skillMatches'][0]
        assert first_match['jobSkill'] == 'Python'
        assert first_match['resumeSkill'] == 'Python'
        assert first_match['isSynonymMatch'] is False
        assert first_match['baseScore'] == 1.0
        assert first_match['importanceWeight'] == 0.8
        assert first_match['proficiencyLevel'] == 'expert'
        assert first_match['proficiencyBonus'] == 0.2
        assert first_match['finalScore'] == 0.96

        second_match = serialized['skillMatches'][1]
        assert second_match['jobSkill'] == 'JavaScript'
        assert second_match['resumeSkill'] == 'JS'
        assert second_match['isSynonymMatch'] is True
        assert second_match['importanceWeight'] == 0.6

        # Check missing critical skills
        assert serialized['missingCriticalSkills'] == ['AWS']

    def test_serialize_ranked_candidate(self):
        """Test serialization of RankedCandidate object."""
        from src.models import RankedCandidate, ProcessedResume, ResumeDocument, CandidateScore
        from api.serializers import serialize_ranked_candidate

        resume_doc = ResumeDocument(
            file_path='test_resume.txt',
            candidate_name='John Doe',
            raw_text='Test resume content',
            file_format='txt'
        )
        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=['python', 'java'],
            keywords=['software', 'engineer'],
            experience_years=5
        )
        score = CandidateScore(
            total_score=85.5,
            keyword_match_score=80.0,
            skill_match_score=90.0,
            tfidf_similarity_score=86.0,
            matched_keywords=['software', 'engineer'],
            matched_skills=['python', 'java'],
            missing_skills=['kubernetes']
        )
        ranked_candidate = RankedCandidate(
            rank=1,
            resume=processed_resume,
            score=score,
            confidence='high',
            explanation='Top candidate'
        )

        serialized = serialize_ranked_candidate(ranked_candidate)

        assert serialized['rank'] == 1
        assert serialized['candidateName'] == 'John Doe'
        assert serialized['totalScore'] == 85.5
        assert serialized['confidence'] == 'high'
        assert serialized['keywordScore'] == 80.0
        assert serialized['skillScore'] == 90.0
        assert serialized['tfidfScore'] == 86.0
        assert serialized['experienceYears'] == 5
        assert serialized['explanation'] == 'Top candidate'
        assert 'matchedKeywords' in serialized
        assert 'matchedSkills' in serialized
        assert 'missingSkills' in serialized
        # New optional fields should not be present when not provided
        assert 'skillMatches' not in serialized
        assert 'missingCriticalSkills' not in serialized

    def test_serialize_ranked_candidate_with_skill_matches(self):
        """Test serialization of RankedCandidate with skill matches."""
        from src.models import RankedCandidate, ProcessedResume, ResumeDocument, CandidateScore, SkillMatch
        from api.serializers import serialize_ranked_candidate

        resume_doc = ResumeDocument(
            file_path='test_resume.txt',
            candidate_name='Jane Smith',
            raw_text='Test resume content',
            file_format='txt'
        )
        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=['python', 'javascript'],
            keywords=['software', 'engineer'],
            experience_years=7
        )

        skill_matches = [
            SkillMatch(
                job_skill='Python',
                resume_skill='Python',
                is_synonym_match=False,
                base_score=1.0,
                importance_weight=0.9,
                proficiency_level='expert',
                proficiency_bonus=0.2,
                final_score=1.08
            )
        ]

        score = CandidateScore(
            total_score=92.0,
            keyword_match_score=88.0,
            skill_match_score=95.0,
            tfidf_similarity_score=90.0,
            matched_keywords=['software', 'engineer'],
            matched_skills=['python', 'javascript'],
            missing_skills=['docker'],
            skill_matches=skill_matches,
            missing_critical_skills=['kubernetes']
        )

        ranked_candidate = RankedCandidate(
            rank=1,
            resume=processed_resume,
            score=score,
            confidence='high',
            explanation='Excellent candidate'
        )

        serialized = serialize_ranked_candidate(ranked_candidate)

        # Check basic fields
        assert serialized['rank'] == 1
        assert serialized['candidateName'] == 'Jane Smith'
        assert serialized['totalScore'] == 92.0

        # Check new fields are present
        assert 'skillMatches' in serialized
        assert 'missingCriticalSkills' in serialized

        # Check skill matches
        assert len(serialized['skillMatches']) == 1
        match = serialized['skillMatches'][0]
        assert match['jobSkill'] == 'Python'
        assert match['proficiencyLevel'] == 'expert'
        assert match['finalScore'] == 1.08

        # Check missing critical skills
        assert serialized['missingCriticalSkills'] == ['kubernetes']


class TestCSVGeneration:
    """Tests for CSV generation functionality."""

    def test_generate_csv_from_candidates(self):
        """Test CSV generation from ranked candidates."""
        from src.models import RankedCandidate, ProcessedResume, ResumeDocument, CandidateScore
        from api.serializers import generate_csv_from_candidates

        # Create test candidates
        candidates = []
        for i in range(3):
            resume_doc = ResumeDocument(
                file_path=f'resume{i}.txt',
                candidate_name=f'Candidate {i+1}',
                raw_text='Resume content',
                file_format='txt'
            )
            processed_resume = ProcessedResume(
                document=resume_doc,
                skills=['python', 'java'],
                keywords=['software'],
                experience_years=i+3
            )
            score = CandidateScore(
                total_score=90.0 - (i * 5),
                keyword_match_score=85.0,
                skill_match_score=90.0,
                tfidf_similarity_score=88.0,
                matched_keywords=['software'],
                matched_skills=['python', 'java'],
                missing_skills=['kubernetes']
            )
            ranked_candidate = RankedCandidate(
                rank=i+1,
                resume=processed_resume,
                score=score,
                confidence='high' if i == 0 else 'medium',
                explanation=f'Candidate {i+1} explanation'
            )
            candidates.append(ranked_candidate)

        csv_content = generate_csv_from_candidates(candidates)

        # Verify CSV structure
        assert 'Rank,Candidate Name,Total Score' in csv_content
        assert 'Candidate 1' in csv_content
        assert 'Candidate 2' in csv_content
        assert 'Candidate 3' in csv_content
        assert '90.0' in csv_content
        assert '85.0' in csv_content
        assert '80.0' in csv_content
        assert 'high' in csv_content
        assert 'medium' in csv_content

        # Verify CSV has correct number of rows (header + 3 candidates)
        lines = csv_content.strip().split('\n')
        assert len(lines) == 4

    def test_generate_csv_filename(self):
        """Test CSV filename generation with timestamp."""
        from api.serializers import generate_csv_filename

        filename = generate_csv_filename()

        assert filename.startswith('resume_screening_results_')
        assert filename.endswith('.csv')
        assert len(filename) > 30  # Should include timestamp

    def test_csv_with_missing_experience(self):
        """Test CSV generation with candidate having no experience years."""
        from src.models import RankedCandidate, ProcessedResume, ResumeDocument, CandidateScore
        from api.serializers import generate_csv_from_candidates

        resume_doc = ResumeDocument(
            file_path='resume.txt',
            candidate_name='No Experience',
            raw_text='Resume content',
            file_format='txt'
        )
        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=['python'],
            keywords=['software'],
            experience_years=None  # No experience found
        )
        score = CandidateScore(
            total_score=75.0,
            keyword_match_score=70.0,
            skill_match_score=80.0,
            tfidf_similarity_score=75.0,
            matched_keywords=['software'],
            matched_skills=['python'],
            missing_skills=[]
        )
        ranked_candidate = RankedCandidate(
            rank=1,
            resume=processed_resume,
            score=score,
            confidence='medium',
            explanation='Candidate explanation'
        )

        csv_content = generate_csv_from_candidates([ranked_candidate])

        assert 'N/A' in csv_content  # Should show N/A for missing experience


class TestScreenEndpoint:
    """Tests for POST /api/screen endpoint."""

    def test_screen_missing_session_id(self, client):
        """Test screen endpoint with missing session ID."""
        response = client.post('/api/screen',
                               data=json.dumps({}),
                               content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Session ID is required' in str(data)

    def test_screen_invalid_session_id(self, client, app):
        """Test screen endpoint with non-existent session ID."""
        response = client.post('/api/screen',
                               data=json.dumps({'sessionId': 'invalid-id'}),
                               content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_screen_session_without_files(self, client, app):
        """Test screen endpoint with session that has no files."""
        # Create a session without files
        with app.app_context():
            session_id = app.session_manager.create_session()

        response = client.post('/api/screen',
                               data=json.dumps({'sessionId': session_id}),
                               content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    @patch('threading.Thread')
    def test_screen_success(self, mock_thread, client, app):
        """Test successful screening start."""
        # Create a session with files
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.store_files(
                session_id,
                'test_job.txt',
                ['resume1.txt', 'resume2.txt', 'resume3.txt']
            )

        # Mock the threading to prevent actual background execution
        mock_thread_instance = MagicMock()
        mock_thread.return_value = mock_thread_instance

        response = client.post('/api/screen',
                               data=json.dumps({'sessionId': session_id}),
                               content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['sessionId'] == session_id
        assert data['status'] == 'processing'
        assert 'message' in data

        # Verify thread was started
        mock_thread_instance.start.assert_called_once()


class TestStatusEndpoint:
    """Tests for GET /api/status/:sessionId endpoint."""

    def test_status_invalid_session(self, client):
        """Test status endpoint with non-existent session."""
        response = client.get('/api/status/invalid-session-id')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_status_success(self, client, app):
        """Test successful status retrieval."""
        # Create a session
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.update_session(session_id, {
                'status': 'processing',
                'progress': 50,
                'current_step': 'Processing resumes',
                'current_resume': 'test_resume.txt',
                'processed_count': 2,
                'total_count': 5
            })

        response = client.get(f'/api/status/{session_id}')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['sessionId'] == session_id
        assert data['status'] == 'processing'
        assert data['progress'] == 50
        assert data['currentStep'] == 'Processing resumes'
        assert data['currentResume'] == 'test_resume.txt'
        assert data['processedCount'] == 2
        assert data['totalCount'] == 5

    def test_status_completed(self, client, app):
        """Test status for completed session."""
        # Create a completed session
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.update_session(session_id, {
                'status': 'completed',
                'progress': 100,
                'current_step': 'Completed',
                'processed_count': 5,
                'total_count': 5
            })

        response = client.get(f'/api/status/{session_id}')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'completed'
        assert data['progress'] == 100

    def test_status_error(self, client, app):
        """Test status for failed session."""
        # Create a failed session
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.set_error(session_id, 'Test error message')

        response = client.get(f'/api/status/{session_id}')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert data['error'] == 'Test error message'


class TestResultsEndpoint:
    """Tests for GET /api/results/:sessionId endpoint."""

    def test_results_invalid_session(self, client):
        """Test results endpoint with non-existent session."""
        response = client.get('/api/results/invalid-session-id')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Session not found' in data['error']

    def test_results_not_completed(self, client, app):
        """Test results endpoint with session that is not completed."""
        # Create a processing session
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.update_session(session_id, {
                'status': 'processing',
                'progress': 50
            })

        response = client.get(f'/api/results/{session_id}')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'not completed' in data['error'].lower()

    def test_results_success(self, client, app):
        """Test successful results retrieval."""
        from src.models import RankedCandidate, ProcessedResume, ResumeDocument, CandidateScore

        # Create mock results
        resume_doc = ResumeDocument(
            file_path='test_resume.txt',
            candidate_name='John Doe',
            raw_text='Test resume content',
            file_format='txt'
        )
        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=['python', 'java'],
            keywords=['software', 'engineer'],
            experience_years=5
        )
        score = CandidateScore(
            total_score=85.5,
            keyword_match_score=80.0,
            skill_match_score=90.0,
            tfidf_similarity_score=86.0,
            matched_keywords=['software', 'engineer'],
            matched_skills=['python', 'java'],
            missing_skills=['kubernetes']
        )
        ranked_candidate = RankedCandidate(
            rank=1,
            resume=processed_resume,
            score=score,
            confidence='high',
            explanation='Top candidate with strong skills match'
        )

        # Create a completed session with results
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.set_results(session_id, [ranked_candidate])

        response = client.get(f'/api/results/{session_id}')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['sessionId'] == session_id
        assert 'candidates' in data
        assert len(data['candidates']) == 1

        candidate = data['candidates'][0]
        assert candidate['rank'] == 1
        assert candidate['candidateName'] == 'John Doe'
        assert candidate['totalScore'] == 85.5
        assert candidate['confidence'] == 'high'
        assert candidate['keywordScore'] == 80.0
        assert candidate['skillScore'] == 90.0
        assert candidate['tfidfScore'] == 86.0
        assert candidate['experienceYears'] == 5
        assert 'matchedKeywords' in candidate
        assert 'matchedSkills' in candidate
        assert 'missingSkills' in candidate


class TestExportEndpoint:
    """Tests for GET /api/export/:sessionId endpoint."""

    def test_export_invalid_session(self, client):
        """Test export endpoint with non-existent session."""
        response = client.get('/api/export/invalid-session-id')

        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Session not found' in data['error']

    def test_export_not_completed(self, client, app):
        """Test export endpoint with session that is not completed."""
        # Create a processing session
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.update_session(session_id, {
                'status': 'processing',
                'progress': 50
            })

        response = client.get(f'/api/export/{session_id}')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'not completed' in data['error'].lower()

    def test_export_success(self, client, app):
        """Test successful CSV export."""
        from src.models import RankedCandidate, ProcessedResume, ResumeDocument, CandidateScore

        # Create mock results
        resume_doc = ResumeDocument(
            file_path='test_resume.txt',
            candidate_name='Jane Smith',
            raw_text='Test resume content',
            file_format='txt'
        )
        processed_resume = ProcessedResume(
            document=resume_doc,
            skills=['python', 'docker'],
            keywords=['devops', 'cloud'],
            experience_years=3
        )
        score = CandidateScore(
            total_score=78.5,
            keyword_match_score=75.0,
            skill_match_score=82.0,
            tfidf_similarity_score=79.0,
            matched_keywords=['devops', 'cloud'],
            matched_skills=['python', 'docker'],
            missing_skills=['aws']
        )
        ranked_candidate = RankedCandidate(
            rank=1,
            resume=processed_resume,
            score=score,
            confidence='medium',
            explanation='Good candidate with relevant experience'
        )

        # Create a completed session with results
        with app.app_context():
            session_id = app.session_manager.create_session()
            app.session_manager.set_results(session_id, [ranked_candidate])

        response = client.get(f'/api/export/{session_id}')

        assert response.status_code == 200
        assert response.mimetype == 'text/csv'
        assert 'Content-Disposition' in response.headers
        assert 'attachment' in response.headers['Content-Disposition']
        assert 'resume_screening_results_' in response.headers['Content-Disposition']

        # Verify CSV content
        csv_content = response.data.decode('utf-8')
        assert 'Rank,Candidate Name,Total Score' in csv_content
        assert 'Jane Smith' in csv_content
        assert '78.5' in csv_content
        assert 'medium' in csv_content


class TestSynonymsEndpoint:
    """Tests for /api/synonyms endpoints."""

    def test_get_synonyms_success(self, client, app):
        """Test GET /api/synonyms returns correct synonym data."""
        response = client.get('/api/synonyms')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'synonym_groups' in data
        assert isinstance(data['synonym_groups'], list)

        # Verify structure if synonyms exist
        if len(data['synonym_groups']) > 0:
            first_group = data['synonym_groups'][0]
            assert 'primary' in first_group
            assert 'synonyms' in first_group
            assert isinstance(first_group['synonyms'], list)

    def test_get_synonyms_empty_file(self, client, app):
        """Test GET /api/synonyms when file doesn't exist."""
        import os
        from pathlib import Path

        # Temporarily rename the synonyms file if it exists
        synonyms_path = Path('data/synonyms.json')
        backup_path = Path('data/synonyms.json.backup')

        if synonyms_path.exists():
            os.rename(synonyms_path, backup_path)

        try:
            response = client.get('/api/synonyms')

            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'synonym_groups' in data
            assert data['synonym_groups'] == []
        finally:
            # Restore the file
            if backup_path.exists():
                os.rename(backup_path, synonyms_path)

    def test_put_synonyms_success(self, client, app):
        """Test PUT /api/synonyms updates configuration successfully."""
        # Create a new synonym group
        new_synonym = {
            'primary': 'TestSkill',
            'synonyms': ['TS', 'Test-Skill', 'TestingSkill']
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(new_synonym),
                              content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        assert data['primary'] == 'TestSkill'
        assert data['synonyms'] == ['TS', 'Test-Skill', 'TestingSkill']

        # Verify the synonym was added by retrieving it
        get_response = client.get('/api/synonyms')
        get_data = json.loads(get_response.data)

        found = False
        for group in get_data['synonym_groups']:
            if group['primary'].lower() == 'testskill':
                found = True
                assert group['synonyms'] == [
                    'TS', 'Test-Skill', 'TestingSkill']
                break

        assert found, "Synonym group was not found after update"

    def test_put_synonyms_update_existing(self, client, app):
        """Test PUT /api/synonyms updates existing synonym group."""
        # First, add a synonym group
        initial_synonym = {
            'primary': 'UpdateTest',
            'synonyms': ['UT1', 'UT2']
        }

        client.put('/api/synonyms',
                   data=json.dumps(initial_synonym),
                   content_type='application/json')

        # Now update it
        updated_synonym = {
            'primary': 'UpdateTest',
            'synonyms': ['UT1', 'UT2', 'UT3', 'UT4']
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(updated_synonym),
                              content_type='application/json')

        assert response.status_code == 200

        # Verify the update
        get_response = client.get('/api/synonyms')
        get_data = json.loads(get_response.data)

        found = False
        for group in get_data['synonym_groups']:
            if group['primary'].lower() == 'updatetest':
                found = True
                assert len(group['synonyms']) == 4
                assert 'UT3' in group['synonyms']
                assert 'UT4' in group['synonyms']
                break

        assert found

    def test_put_synonyms_missing_primary(self, client):
        """Test PUT /api/synonyms with missing primary field."""
        invalid_data = {
            'synonyms': ['test1', 'test2']
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Primary skill is required' in str(data)

    def test_put_synonyms_missing_synonyms(self, client):
        """Test PUT /api/synonyms with missing synonyms field."""
        invalid_data = {
            'primary': 'TestSkill'
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Synonyms array is required' in str(data)

    def test_put_synonyms_invalid_primary_type(self, client):
        """Test PUT /api/synonyms with invalid primary type."""
        invalid_data = {
            'primary': 123,
            'synonyms': ['test1', 'test2']
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'non-empty string' in str(data).lower()

    def test_put_synonyms_invalid_synonyms_type(self, client):
        """Test PUT /api/synonyms with invalid synonyms type."""
        invalid_data = {
            'primary': 'TestSkill',
            'synonyms': 'not-an-array'
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'array' in str(data).lower()

    def test_put_synonyms_empty_synonym_in_array(self, client):
        """Test PUT /api/synonyms with empty string in synonyms array."""
        invalid_data = {
            'primary': 'TestSkill',
            'synonyms': ['valid', '', 'also-valid']
        }

        response = client.put('/api/synonyms',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'non-empty strings' in str(data).lower()


class TestWeightsEndpoint:
    """Tests for /api/weights endpoints."""

    def test_get_weights_success(self, client, app):
        """Test GET /api/weights returns default weights."""
        response = client.get('/api/weights')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'skill_weights' in data
        assert isinstance(data['skill_weights'], dict)

    def test_get_weights_empty_file(self, client, app):
        """Test GET /api/weights when file doesn't exist."""
        import os
        from pathlib import Path

        # Temporarily rename the weights file if it exists
        weights_path = Path('data/default_weights.json')
        backup_path = Path('data/default_weights.json.backup')

        if weights_path.exists():
            os.rename(weights_path, backup_path)

        try:
            response = client.get('/api/weights')

            assert response.status_code == 200
            data = json.loads(response.data)
            assert 'skill_weights' in data
            assert data['skill_weights'] == {}
        finally:
            # Restore the file
            if backup_path.exists():
                os.rename(backup_path, weights_path)

    def test_put_weights_success(self, client, app):
        """Test PUT /api/weights updates weights successfully."""
        new_weight = {
            'skill': 'TestSkill',
            'weight': 0.75
        }

        response = client.put('/api/weights',
                              data=json.dumps(new_weight),
                              content_type='application/json')

        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        assert data['skill'] == 'TestSkill'
        assert data['weight'] == 0.75

        # Verify the weight was added by retrieving it
        get_response = client.get('/api/weights')
        get_data = json.loads(get_response.data)

        assert 'TestSkill' in get_data['skill_weights']
        assert get_data['skill_weights']['TestSkill'] == 0.75

    def test_put_weights_update_existing(self, client, app):
        """Test PUT /api/weights updates existing weight."""
        # First, add a weight
        initial_weight = {
            'skill': 'UpdateWeightTest',
            'weight': 0.5
        }

        client.put('/api/weights',
                   data=json.dumps(initial_weight),
                   content_type='application/json')

        # Now update it
        updated_weight = {
            'skill': 'UpdateWeightTest',
            'weight': 0.9
        }

        response = client.put('/api/weights',
                              data=json.dumps(updated_weight),
                              content_type='application/json')

        assert response.status_code == 200

        # Verify the update
        get_response = client.get('/api/weights')
        get_data = json.loads(get_response.data)

        assert 'UpdateWeightTest' in get_data['skill_weights']
        assert get_data['skill_weights']['UpdateWeightTest'] == 0.9

    def test_put_weights_missing_skill(self, client):
        """Test PUT /api/weights with missing skill field."""
        invalid_data = {
            'weight': 0.5
        }

        response = client.put('/api/weights',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Skill name is required' in str(data)

    def test_put_weights_missing_weight(self, client):
        """Test PUT /api/weights with missing weight field."""
        invalid_data = {
            'skill': 'TestSkill'
        }

        response = client.put('/api/weights',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Weight value is required' in str(data)

    def test_put_weights_invalid_skill_type(self, client):
        """Test PUT /api/weights with invalid skill type."""
        invalid_data = {
            'skill': 123,
            'weight': 0.5
        }

        response = client.put('/api/weights',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'non-empty string' in str(data).lower()

    def test_put_weights_invalid_weight_type(self, client):
        """Test PUT /api/weights with invalid weight type."""
        invalid_data = {
            'skill': 'TestSkill',
            'weight': 'not-a-number'
        }

        response = client.put('/api/weights',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'number' in str(data).lower()

    def test_put_weights_out_of_range_low(self, client):
        """Test PUT /api/weights with weight below 0.0."""
        invalid_data = {
            'skill': 'TestSkill',
            'weight': -0.5
        }

        response = client.put('/api/weights',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'between 0.0 and 1.0' in str(data)

    def test_put_weights_out_of_range_high(self, client):
        """Test PUT /api/weights with weight above 1.0."""
        invalid_data = {
            'skill': 'TestSkill',
            'weight': 1.5
        }

        response = client.put('/api/weights',
                              data=json.dumps(invalid_data),
                              content_type='application/json')

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'between 0.0 and 1.0' in str(data)

    def test_put_weights_boundary_values(self, client):
        """Test PUT /api/weights with boundary values 0.0 and 1.0."""
        # Test 0.0
        min_weight = {
            'skill': 'MinWeight',
            'weight': 0.0
        }

        response = client.put('/api/weights',
                              data=json.dumps(min_weight),
                              content_type='application/json')

        assert response.status_code == 200

        # Test 1.0
        max_weight = {
            'skill': 'MaxWeight',
            'weight': 1.0
        }

        response = client.put('/api/weights',
                              data=json.dumps(max_weight),
                              content_type='application/json')

        assert response.status_code == 200

        # Verify both were saved
        get_response = client.get('/api/weights')
        get_data = json.loads(get_response.data)

        assert get_data['skill_weights']['MinWeight'] == 0.0
        assert get_data['skill_weights']['MaxWeight'] == 1.0
