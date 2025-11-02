"""
Integration tests for API workflow.
Tests complete workflow from upload to results, error scenarios, and concurrent sessions.
"""

import pytest
import json
import time
import os
import io
import threading
from pathlib import Path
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


def create_test_file(filename, content='Test content'):
    """
    Helper function to create test file objects.

    Args:
        filename: Name of the file
        content: Content to put in the file

    Returns:
        FileStorage object
    """
    return FileStorage(
        stream=io.BytesIO(content.encode('utf-8')),
        filename=filename,
        content_type='text/plain'
    )


def load_sample_file(filepath):
    """
    Load a sample file from the data directory.

    Args:
        filepath: Path to the sample file

    Returns:
        FileStorage object
    """
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()

    return FileStorage(
        stream=io.BytesIO(content.encode('utf-8')),
        filename=os.path.basename(filepath),
        content_type='text/plain'
    )


class TestCompleteWorkflow:
    """Tests for complete workflow from upload to results."""

    def test_full_workflow_synchronous(self, client, app):
        """Test complete workflow with synchronous processing (no background thread)."""
        # Check if sample files exist
        sample_dir = Path('data/sample_resumes')
        job_desc_file = Path('data/sample_job_description.txt')

        if not sample_dir.exists() or not job_desc_file.exists():
            pytest.skip('Sample data files not found')

        resume_files = list(sample_dir.glob('*.txt'))
        if len(resume_files) < 3:
            pytest.skip('Not enough sample resume files')

        # Step 1: Upload files
        data = {
            'jobDescription': load_sample_file(str(job_desc_file)),
            'resumes': [load_sample_file(str(f)) for f in resume_files[:3]]
        }

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert upload_response.status_code == 200

        upload_data = json.loads(upload_response.data)
        session_id = upload_data['sessionId']
        assert session_id is not None
        assert upload_data['resumeCount'] == 3

        # Step 2: Manually run the screening pipeline (synchronous)
        with app.app_context():
            from src.main import ResumeScreeningPipeline
            from api.routes import process_screening_background

            session = app.session_manager.get_session(session_id)
            assert session is not None

            # Get file paths
            job_desc_path = session['files']['job_description']
            resume_paths = session['files']['resumes']

            # Run pipeline directly
            from src.document_loader import DocumentLoader
            from src.nlp_processor import NLPProcessor
            from src.scoring_engine import ScoringEngine
            from src.ranking_engine import RankingEngine
            from src.models import ProcessedResume

            # Initialize components
            document_loader = DocumentLoader()
            nlp_processor = NLPProcessor()
            scoring_engine = ScoringEngine()
            ranking_engine = RankingEngine()

            # Load documents
            resume_documents = document_loader.load_resumes(resume_paths)
            job_description = document_loader.load_job_description(
                job_desc_path)

            # Process job description
            job_description.keywords = nlp_processor.extract_keywords(
                job_description.raw_text, top_n=20
            )
            job_description.entities = nlp_processor.extract_entities(
                job_description.raw_text
            )
            job_skills = nlp_processor.extract_skills(job_description.raw_text)
            job_description.required_skills = nlp_processor.normalize_skills(
                job_skills)

            # Process resumes
            processed_resumes = []
            for resume_doc in resume_documents:
                entities = nlp_processor.extract_entities(resume_doc.raw_text)
                resume_skills = nlp_processor.extract_skills(
                    resume_doc.raw_text)
                normalized_skills = nlp_processor.normalize_skills(
                    resume_skills)
                keywords = nlp_processor.extract_keywords(
                    resume_doc.raw_text, top_n=20)
                experience_years = nlp_processor.extract_experience_years(
                    resume_doc.raw_text)

                processed_resume = ProcessedResume(
                    document=resume_doc,
                    entities=entities,
                    skills=normalized_skills,
                    keywords=keywords,
                    experience_years=experience_years
                )
                processed_resumes.append(processed_resume)

            # Calculate scores
            candidate_scores = [
                scoring_engine.calculate_score(pr, job_description)
                for pr in processed_resumes
            ]

            # Rank candidates
            ranked_candidates = ranking_engine.rank_candidates(
                processed_resumes, candidate_scores
            )

            # Generate explanations
            for candidate in ranked_candidates:
                candidate.explanation = ranking_engine.generate_explanation(
                    candidate, job_description
                )

            # Store results
            app.session_manager.set_results(session_id, ranked_candidates)

        # Step 3: Verify status shows completed
        status_response = client.get(f'/api/status/{session_id}')
        assert status_response.status_code == 200

        status_data = json.loads(status_response.data)
        assert status_data['status'] == 'completed'
        assert status_data['progress'] == 100

        # Step 4: Get results
        results_response = client.get(f'/api/results/{session_id}')
        assert results_response.status_code == 200

        results_data = json.loads(results_response.data)
        assert 'candidates' in results_data
        assert len(results_data['candidates']) == 3

        # Verify candidate structure
        for candidate in results_data['candidates']:
            assert 'rank' in candidate
            assert 'candidateName' in candidate
            assert 'totalScore' in candidate
            assert 'confidence' in candidate
            assert 'keywordScore' in candidate
            assert 'skillScore' in candidate
            assert 'tfidfScore' in candidate
            assert 'matchedKeywords' in candidate
            assert 'matchedSkills' in candidate
            assert 'missingSkills' in candidate

        # Verify candidates are ranked in descending order
        for i in range(len(results_data['candidates']) - 1):
            assert results_data['candidates'][i]['totalScore'] >= results_data['candidates'][i+1]['totalScore']

        # Step 5: Export to CSV
        export_response = client.get(f'/api/export/{session_id}')
        assert export_response.status_code == 200
        assert export_response.mimetype == 'text/csv'

        csv_content = export_response.data.decode('utf-8')
        assert 'Rank,Candidate Name,Total Score' in csv_content
        assert len(csv_content.split('\n')) >= 4  # Header + 3 candidates

    def test_workflow_with_mock_data(self, client, app):
        """Test complete workflow with mock data (no real processing)."""
        # Step 1: Upload files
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

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert upload_response.status_code == 200

        upload_data = json.loads(upload_response.data)
        session_id = upload_data['sessionId']

        # Verify session was created with correct data
        with app.app_context():
            session = app.session_manager.get_session(session_id)
            assert session is not None
            assert session['status'] == 'uploaded'
            assert session['total_count'] == 3
            assert len(session['files']['resumes']) == 3

        # Step 2: Verify we can get status before screening starts
        status_response = client.get(f'/api/status/{session_id}')
        assert status_response.status_code == 200

        status_data = json.loads(status_response.data)
        assert status_data['status'] == 'uploaded'

        # Step 3: Verify results endpoint returns error before completion
        results_response = client.get(f'/api/results/{session_id}')
        assert results_response.status_code == 400

        # Step 4: Verify export endpoint returns error before completion
        export_response = client.get(f'/api/export/{session_id}')
        assert export_response.status_code == 400


class TestErrorScenarios:
    """Tests for error handling in the API workflow."""

    def test_screen_with_invalid_files(self, client, app):
        """Test screening with files that cause processing errors."""
        # Upload files with minimal content that might cause issues
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1.txt', 'Empty resume'),
                create_test_file('resume2.txt', 'Another empty resume'),
                create_test_file('resume3.txt', 'Yet another empty resume')
            ]
        }

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert upload_response.status_code == 200

        upload_data = json.loads(upload_response.data)
        session_id = upload_data['sessionId']

        # Start screening
        screen_response = client.post(
            '/api/screen',
            data=json.dumps({'sessionId': session_id}),
            content_type='application/json'
        )
        assert screen_response.status_code == 200

        # Wait a bit for processing to attempt
        time.sleep(2)

        # Check status - it might be error or completed depending on how the system handles minimal content
        status_response = client.get(f'/api/status/{session_id}')
        assert status_response.status_code == 200

        status_data = json.loads(status_response.data)
        # Status should be either 'error', 'processing', or 'completed'
        assert status_data['status'] in ['error', 'processing', 'completed']

    def test_upload_then_delete_session(self, client, app):
        """Test deleting a session after upload."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.txt', 'Resume content'),
                create_test_file('resume3.txt', 'Resume content')
            ]
        }

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert upload_response.status_code == 200

        upload_data = json.loads(upload_response.data)
        session_id = upload_data['sessionId']

        # Delete session
        with app.app_context():
            success = app.session_manager.delete_session(session_id)
            assert success is True

        # Verify session is gone
        status_response = client.get(f'/api/status/{session_id}')
        assert status_response.status_code == 404

    def test_access_nonexistent_endpoints(self, client):
        """Test accessing non-existent API endpoints."""
        response = client.get('/api/nonexistent')
        assert response.status_code == 404

        response = client.post('/api/nonexistent')
        assert response.status_code == 404

    def test_malformed_json_request(self, client):
        """Test sending malformed JSON to screen endpoint."""
        response = client.post(
            '/api/screen',
            data='invalid json{',
            content_type='application/json'
        )
        # Flask will return 400 for invalid JSON
        assert response.status_code in [400, 500]

    def test_screen_without_session_id(self, client):
        """Test starting screening without providing session ID."""
        response = client.post(
            '/api/screen',
            data=json.dumps({}),
            content_type='application/json'
        )
        assert response.status_code == 400

        data = json.loads(response.data)
        assert 'error' in data

    def test_screen_with_nonexistent_session(self, client):
        """Test starting screening with non-existent session ID."""
        response = client.post(
            '/api/screen',
            data=json.dumps({'sessionId': 'nonexistent-session-id'}),
            content_type='application/json'
        )
        assert response.status_code == 400

        data = json.loads(response.data)
        assert 'error' in data

    def test_results_before_completion(self, client, app):
        """Test accessing results before screening is complete."""
        # Upload files
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.txt', 'Resume content'),
                create_test_file('resume3.txt', 'Resume content')
            ]
        }

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        session_id = json.loads(upload_response.data)['sessionId']

        # Try to get results before screening
        results_response = client.get(f'/api/results/{session_id}')
        assert results_response.status_code == 400

    def test_export_before_completion(self, client, app):
        """Test exporting results before screening is complete."""
        # Upload files
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.txt', 'Resume content'),
                create_test_file('resume3.txt', 'Resume content')
            ]
        }

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        session_id = json.loads(upload_response.data)['sessionId']

        # Try to export before screening
        export_response = client.get(f'/api/export/{session_id}')
        assert export_response.status_code == 400

    def test_upload_with_insufficient_resumes(self, client):
        """Test uploading with fewer than 3 resumes."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.txt', 'Resume content')
            ]
        }

        response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert response.status_code == 400

        data = json.loads(response.data)
        assert 'error' in data

    def test_upload_with_invalid_file_type(self, client):
        """Test uploading with unsupported file type."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                FileStorage(
                    stream=io.BytesIO(b'content'),
                    filename='resume1.exe',
                    content_type='application/x-msdownload'
                ),
                create_test_file('resume2.txt', 'Resume content'),
                create_test_file('resume3.txt', 'Resume content')
            ]
        }

        response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert response.status_code == 400

        data = json.loads(response.data)
        assert 'error' in data

    def test_upload_with_short_job_description(self, client):
        """Test uploading with job description that's too short."""
        data = {
            'jobDescription': create_test_file('job.txt', 'Short'),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.txt', 'Resume content'),
                create_test_file('resume3.txt', 'Resume content')
            ]
        }

        response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        assert response.status_code == 400

        data = json.loads(response.data)
        assert 'error' in data


class TestConcurrentSessions:
    """Tests for handling multiple concurrent sessions."""

    def test_multiple_sessions_sequential(self, client, app):
        """Test creating multiple sessions sequentially."""
        session_ids = []

        for i in range(3):
            data = {
                'jobDescription': create_test_file(f'job{i}.txt', f'Software engineer position {i} requiring Python Django REST API development experience'),
                'resumes': [
                    create_test_file(
                        f'resume{i}_1.txt', f'Resume {i}_1 content'),
                    create_test_file(
                        f'resume{i}_2.txt', f'Resume {i}_2 content'),
                    create_test_file(
                        f'resume{i}_3.txt', f'Resume {i}_3 content')
                ]
            }

            upload_response = client.post(
                '/api/upload', data=data, content_type='multipart/form-data')
            assert upload_response.status_code == 200

            upload_data = json.loads(upload_response.data)
            session_ids.append(upload_data['sessionId'])

        # Verify all sessions exist and are independent
        assert len(session_ids) == 3
        assert len(set(session_ids)) == 3  # All unique

        for session_id in session_ids:
            status_response = client.get(f'/api/status/{session_id}')
            assert status_response.status_code == 200

            status_data = json.loads(status_response.data)
            assert status_data['sessionId'] == session_id

    def test_concurrent_uploads(self, client, app):
        """Test handling concurrent file uploads."""
        results = []
        errors = []

        def upload_files(index):
            try:
                data = {
                    'jobDescription': create_test_file(f'job{index}.txt', f'Software engineer position {index} requiring Python Django REST API development experience'),
                    'resumes': [
                        create_test_file(
                            f'resume{index}_1.txt', f'Resume {index}_1 content'),
                        create_test_file(
                            f'resume{index}_2.txt', f'Resume {index}_2 content'),
                        create_test_file(
                            f'resume{index}_3.txt', f'Resume {index}_3 content')
                    ]
                }

                response = client.post(
                    '/api/upload', data=data, content_type='multipart/form-data')
                results.append((index, response.status_code,
                               json.loads(response.data)))
            except Exception as e:
                errors.append((index, str(e)))

        # Create threads for concurrent uploads
        threads = []
        for i in range(5):
            thread = threading.Thread(target=upload_files, args=(i,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Verify all uploads succeeded
        assert len(errors) == 0, f'Errors occurred: {errors}'
        assert len(results) == 5

        for index, status_code, data in results:
            assert status_code == 200, f'Upload {index} failed with status {status_code}'
            assert 'sessionId' in data

    def test_session_isolation(self, client, app):
        """Test that sessions are properly isolated from each other."""
        # Create two sessions
        data1 = {
            'jobDescription': create_test_file('job1.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1_1.txt', 'Resume content'),
                create_test_file('resume1_2.txt', 'Resume content'),
                create_test_file('resume1_3.txt', 'Resume content')
            ]
        }

        data2 = {
            'jobDescription': create_test_file('job2.txt', 'Data scientist position requiring machine learning skills and Python programming experience'),
            'resumes': [
                create_test_file('resume2_1.txt', 'Resume content'),
                create_test_file('resume2_2.txt', 'Resume content'),
                create_test_file('resume2_3.txt', 'Resume content')
            ]
        }

        response1 = client.post('/api/upload', data=data1,
                                content_type='multipart/form-data')
        response2 = client.post('/api/upload', data=data2,
                                content_type='multipart/form-data')

        session_id1 = json.loads(response1.data)['sessionId']
        session_id2 = json.loads(response2.data)['sessionId']

        # Verify sessions are different
        assert session_id1 != session_id2

        # Update session 1
        with app.app_context():
            app.session_manager.update_progress(
                session_id1, 50, 'Processing session 1')

        # Verify session 2 is not affected
        status_response2 = client.get(f'/api/status/{session_id2}')
        status_data2 = json.loads(status_response2.data)
        assert status_data2['progress'] == 0  # Should still be at 0

        # Verify session 1 was updated
        status_response1 = client.get(f'/api/status/{session_id1}')
        status_data1 = json.loads(status_response1.data)
        assert status_data1['progress'] == 50

    def test_concurrent_status_checks(self, client, app):
        """Test concurrent status checks on the same session."""
        # Create a session
        data = {
            'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
            'resumes': [
                create_test_file('resume1.txt', 'Resume content'),
                create_test_file('resume2.txt', 'Resume content'),
                create_test_file('resume3.txt', 'Resume content')
            ]
        }

        upload_response = client.post(
            '/api/upload', data=data, content_type='multipart/form-data')
        session_id = json.loads(upload_response.data)['sessionId']

        results = []
        errors = []

        def check_status(index):
            try:
                response = client.get(f'/api/status/{session_id}')
                results.append((index, response.status_code,
                               json.loads(response.data)))
            except Exception as e:
                errors.append((index, str(e)))

        # Create threads for concurrent status checks
        threads = []
        for i in range(10):
            thread = threading.Thread(target=check_status, args=(i,))
            threads.append(thread)
            thread.start()

        # Wait for all threads to complete
        for thread in threads:
            thread.join()

        # Verify all status checks succeeded
        assert len(errors) == 0, f'Errors occurred: {errors}'
        assert len(results) == 10

        for index, status_code, data in results:
            assert status_code == 200
            assert data['sessionId'] == session_id

    def test_multiple_sessions_with_different_file_counts(self, client, app):
        """Test creating sessions with different numbers of resumes."""
        session_ids = []

        # Create sessions with 3, 4, and 5 resumes
        for resume_count in [3, 4, 5]:
            resumes = [
                create_test_file(f'resume{i}.txt', f'Resume {i} content')
                for i in range(resume_count)
            ]

            data = {
                'jobDescription': create_test_file('job.txt', 'Software engineer position requiring Python Django REST API development experience'),
                'resumes': resumes
            }

            upload_response = client.post(
                '/api/upload', data=data, content_type='multipart/form-data')
            assert upload_response.status_code == 200

            upload_data = json.loads(upload_response.data)
            session_ids.append(upload_data['sessionId'])
            assert upload_data['resumeCount'] == resume_count

        # Verify all sessions exist with correct counts
        for i, session_id in enumerate(session_ids):
            with app.app_context():
                session = app.session_manager.get_session(session_id)
                assert session is not None
                assert session['total_count'] == [3, 4, 5][i]


class TestHealthCheck:
    """Tests for health check endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get('/health')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['status'] == 'healthy'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
