"""
API route definitions for Resume Screening Web UI.
Defines REST endpoints for file upload, screening, status, and results.
"""

import os
from flask import Blueprint, request, jsonify, current_app
from werkzeug.utils import secure_filename
import logging

from api.validators import (
    validate_upload_request,
    validate_job_description_content,
    format_error_response
)

logger = logging.getLogger(__name__)

# Create blueprint for API routes
api_blueprint = Blueprint('api', __name__)


def process_screening_background(session_id: str, app):
    """
    Background worker for processing screening pipeline.

    This function runs in a separate thread to process resumes without blocking
    the API response. It updates session progress at each step and stores results
    when complete.

    Args:
        session_id: Session identifier for tracking progress
        app: Flask application instance
    """
    from src.main import ResumeScreeningPipeline
    from src.document_loader import DocumentLoader
    from src.nlp_processor import NLPProcessor
    from src.models import ProcessedResume
    import os
    import time

    logger.info(f'Background processing started for session: {session_id}')

    try:
        # Use the passed app instance to access the same session manager
        with app.app_context():
            session_manager = app.session_manager
            session = session_manager.get_session(session_id)

            if not session:
                logger.error(
                    f'Session not found in background worker: {session_id}')
                return

            # Get file paths from session
            job_desc_path = session['files']['job_description']
            resume_paths = session['files']['resumes']

            logger.info(
                f'Processing {len(resume_paths)} resumes for session {session_id}')

            # Initialize pipeline components
            session_manager.update_progress(
                session_id, 5, 'Initializing pipeline components'
            )

            document_loader = DocumentLoader()
            nlp_processor = NLPProcessor()

            # Step 1: Load documents (5-15%)
            session_manager.update_progress(
                session_id, 10, 'Loading documents'
            )

            resume_documents = document_loader.load_resumes(resume_paths)
            job_description = document_loader.load_job_description(
                job_desc_path)

            logger.info(
                f'Loaded {len(resume_documents)} resumes and job description')

            # Step 2: Process job description (15-25%)
            session_manager.update_progress(
                session_id, 20, 'Processing job description'
            )

            job_description.keywords = nlp_processor.extract_keywords(
                job_description.raw_text, top_n=20
            )
            job_description.entities = nlp_processor.extract_entities(
                job_description.raw_text
            )
            job_skills = nlp_processor.extract_skills_with_context(
                job_description.raw_text)
            job_description.required_skills = nlp_processor.normalize_skills(
                job_skills)

            # Analyze importance weights for skills
            from src.importance_weight_analyzer import ImportanceWeightAnalyzer
            import time

            try:
                weight_start = time.time()
                importance_analyzer = ImportanceWeightAnalyzer()
                job_description.skill_weights = importance_analyzer.analyze_job_description(
                    job_description.raw_text,
                    job_description.required_skills
                )
                weight_time = time.time() - weight_start

                # Count weight categories
                critical_count = sum(
                    1 for w in job_description.skill_weights.values() if w > 0.7)
                preferred_count = sum(
                    1 for w in job_description.skill_weights.values() if w < 0.5)

                logger.info(
                    f'Importance weight analysis completed in {weight_time:.3f}s. '
                    f'Assigned weights to {len(job_description.skill_weights)} skills: '
                    f'{critical_count} critical, {preferred_count} preferred'
                )
            except Exception as e:
                logger.warning(
                    f'Failed to analyze importance weights: {str(e)}. Using default weights.')
                # Fallback to default weights (0.5 for all skills)
                job_description.skill_weights = {
                    skill: 0.5 for skill in job_description.required_skills}

            logger.info(f'Extracted {len(job_description.keywords)} keywords and '
                        f'{len(job_description.required_skills)} skills from job description')

            # Step 3: Process resumes with NLP (25-60%)
            session_manager.update_progress(
                session_id, 25, 'Processing resumes with NLP',
                processed_count=0
            )

            processed_resumes = []
            total_resumes = len(resume_documents)

            for i, resume_doc in enumerate(resume_documents):
                current_resume_name = os.path.basename(resume_doc.file_path)
                progress = 25 + int((i / total_resumes) * 35)

                session_manager.update_progress(
                    session_id,
                    progress,
                    'Processing resumes with NLP',
                    current_resume=current_resume_name,
                    processed_count=i
                )

                logger.info(
                    f'Processing resume {i+1}/{total_resumes}: {current_resume_name}')

                try:
                    # Extract entities
                    entities = nlp_processor.extract_entities(
                        resume_doc.raw_text)

                    # Extract and normalize skills
                    resume_skills = nlp_processor.extract_skills_with_context(
                        resume_doc.raw_text)
                    normalized_skills = nlp_processor.normalize_skills(
                        resume_skills)

                    # Extract keywords
                    keywords = nlp_processor.extract_keywords(
                        resume_doc.raw_text, top_n=20)

                    # Extract experience years
                    experience_years = nlp_processor.extract_experience_years(
                        resume_doc.raw_text)

                    # Detect skill proficiencies with error handling
                    try:
                        prof_start = time.time()
                        skill_proficiencies = nlp_processor.detect_skill_proficiencies(
                            resume_doc.raw_text, normalized_skills)
                        prof_time = time.time() - prof_start

                        # Count proficiency levels
                        expert_count = sum(
                            1 for p in skill_proficiencies.values() if p == 'expert')
                        beginner_count = sum(
                            1 for p in skill_proficiencies.values() if p == 'beginner')

                        logger.info(
                            f'Proficiency detection for {current_resume_name} completed in {prof_time:.3f}s. '
                            f'{expert_count} expert, {beginner_count} beginner skills detected'
                        )
                    except Exception as e:
                        logger.warning(
                            f'Failed to detect proficiencies for {current_resume_name}: {str(e)}. Using defaults.')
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

                except Exception as e:
                    logger.error(
                        f'Failed to process resume {current_resume_name}: {str(e)}')
                    # Continue with other resumes
                    continue

            if not processed_resumes:
                raise ValueError('No resumes were successfully processed')

            session_manager.update_progress(
                session_id, 60, 'Processing resumes with NLP',
                processed_count=total_resumes
            )

            # Step 4: Calculate scores (60-75%)
            session_manager.update_progress(
                session_id, 65, 'Calculating candidate scores'
            )

            from src.scoring_engine import ScoringEngine
            scoring_engine = ScoringEngine()

            candidate_scores = []
            for processed_resume in processed_resumes:
                score = scoring_engine.calculate_score(
                    processed_resume, job_description)
                candidate_scores.append(score)

            logger.info(
                f'Calculated scores for {len(candidate_scores)} candidates')

            # Step 5: Rank candidates (75-90%)
            session_manager.update_progress(
                session_id, 80, 'Ranking candidates'
            )

            from src.ranking_engine import RankingEngine
            ranking_engine = RankingEngine()

            ranked_candidates = ranking_engine.rank_candidates(
                processed_resumes, candidate_scores
            )

            # Generate explanations
            for candidate in ranked_candidates:
                candidate.explanation = ranking_engine.generate_explanation(
                    candidate, job_description
                )

            logger.info(f'Ranked {len(ranked_candidates)} candidates')

            # Step 6: Store results (90-100%)
            session_manager.update_progress(
                session_id, 95, 'Finalizing results'
            )

            # Store results in session
            session_manager.set_results(session_id, ranked_candidates)

            logger.info(
                f'Screening completed successfully for session: {session_id}')

    except Exception as e:
        logger.error(f'Background processing failed for session {session_id}: {str(e)}',
                     exc_info=True)

        # Update session with error
        try:
            with app.app_context():
                session_manager = app.session_manager
                session_manager.set_error(session_id, str(e))
        except Exception as update_error:
            logger.error(
                f'Failed to update session with error: {update_error}')


@api_blueprint.route('/upload', methods=['POST'])
def upload_files():
    """
    Upload job description and resume files.
    Endpoint: POST /api/upload

    Accepts multipart/form-data with:
    - jobDescription: single file (.txt, .pdf, .docx)
    - resumes: multiple files (.txt, .pdf, .docx)

    Returns:
    - 200: Success with session ID and file metadata
    - 400: Validation error
    - 500: Server error
    """
    logger.info('Upload endpoint called')

    try:
        # Check if files are present in request
        if 'jobDescription' not in request.files:
            logger.warning('No job description file in request')
            return jsonify(format_error_response(
                'Validation failed',
                ['Job description file is required']
            )), 400

        if 'resumes' not in request.files:
            logger.warning('No resume files in request')
            return jsonify(format_error_response(
                'Validation failed',
                ['Resume files are required']
            )), 400

        # Get files from request
        job_description = request.files['jobDescription']
        resume_files = request.files.getlist('resumes')

        # Validate upload request
        is_valid, errors = validate_upload_request(
            job_description, resume_files)
        if not is_valid:
            logger.warning(f'Upload validation failed: {errors}')
            return jsonify(format_error_response('Validation failed', errors)), 400

        # Create new session
        session_manager = current_app.session_manager
        session_id = session_manager.create_session()
        logger.info(f'Created session {session_id} for file upload')

        # Save job description file
        job_desc_filename = secure_filename(job_description.filename)
        job_desc_path = session_manager.get_session_file_path(
            session_id, job_desc_filename)
        job_description.save(job_desc_path)
        logger.info(f'Saved job description: {job_desc_filename}')

        # Validate job description content (word count)
        is_valid, error_msg = validate_job_description_content(job_desc_path)
        if not is_valid:
            # Clean up session if validation fails
            session_manager.delete_session(session_id)
            return jsonify(format_error_response('Validation failed', [error_msg])), 400

        # Save resume files
        resume_paths = []
        resume_names = []
        for resume_file in resume_files:
            resume_filename = secure_filename(resume_file.filename)
            resume_path = session_manager.get_session_file_path(
                session_id, resume_filename)
            resume_file.save(resume_path)
            resume_paths.append(resume_path)
            resume_names.append(resume_filename)
            logger.debug(f'Saved resume: {resume_filename}')

        logger.info(
            f'Saved {len(resume_files)} resume files for session {session_id}')

        # Store file paths in session
        session_manager.store_files(session_id, job_desc_path, resume_paths)

        # Update session status
        session_manager.update_session(session_id, {'status': 'uploaded'})

        # Return success response
        response = {
            'sessionId': session_id,
            'jobDescriptionName': job_desc_filename,
            'resumeCount': len(resume_files),
            'resumeNames': resume_names
        }

        logger.info(f'Upload successful for session {session_id}')
        return jsonify(response), 200

    except Exception as e:
        logger.error(f'Upload failed with error: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Upload failed',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/screen', methods=['POST'])
def start_screening():
    """
    Start the screening process for a session.
    Endpoint: POST /api/screen

    Accepts JSON body with:
    - sessionId: string (required)

    Returns:
    - 200: Processing started successfully
    - 400: Invalid request or session not found
    - 500: Server error
    """
    logger.info('Screen endpoint called')

    try:
        # Get request data
        data = request.get_json()

        if not data or 'sessionId' not in data:
            logger.warning('No session ID provided in request')
            return jsonify(format_error_response(
                'Validation failed',
                ['Session ID is required']
            )), 400

        session_id = data['sessionId']
        logger.info(f'Starting screening for session: {session_id}')

        # Validate session exists
        session_manager = current_app.session_manager
        session = session_manager.get_session(session_id)

        if not session:
            logger.warning(f'Session not found: {session_id}')
            return jsonify(format_error_response(
                'Session not found',
                [f'No session found with ID: {session_id}']
            )), 400

        # Check if session has files
        if not session['files']['job_description'] or not session['files']['resumes']:
            logger.warning(f'Session {session_id} has no files uploaded')
            return jsonify(format_error_response(
                'Invalid session',
                ['Session must have job description and resume files uploaded']
            )), 400

        # Initialize progress tracking
        session_manager.update_session(session_id, {
            'status': 'processing',
            'progress': 0,
            'current_step': 'Initializing screening process',
            'current_resume': None,
            'processed_count': 0
        })

        # Import and spawn background processing thread
        from api.routes import process_screening_background
        import threading
        from flask import current_app as app_proxy

        # Get the actual Flask app instance (not the proxy)
        app_instance = app_proxy._get_current_object()

        processing_thread = threading.Thread(
            target=process_screening_background,
            args=(session_id, app_instance),
            daemon=True
        )
        processing_thread.start()

        logger.info(f'Background processing started for session: {session_id}')

        # Return immediate response
        return jsonify({
            'sessionId': session_id,
            'status': 'processing',
            'message': 'Screening started'
        }), 200

    except Exception as e:
        logger.error(f'Failed to start screening: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to start screening',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/status/<session_id>', methods=['GET'])
def get_status(session_id):
    """
    Get current status and progress for a session.
    Endpoint: GET /api/status/:sessionId

    Returns:
    - 200: Session status and progress information
    - 404: Session not found
    - 500: Server error
    """
    logger.info(f'Status endpoint called for session: {session_id}')

    try:
        # Retrieve session from storage
        session_manager = current_app.session_manager
        session = session_manager.get_session(session_id)

        if not session:
            logger.warning(f'Session not found: {session_id}')
            return jsonify({
                'error': 'Session not found',
                'message': f'No session found with ID: {session_id}'
            }), 404

        # Build response with current status and progress
        response = {
            'sessionId': session_id,
            'status': session['status'],
            'progress': session['progress'],
            'currentStep': session['current_step'],
            'currentResume': session['current_resume'],
            'processedCount': session['processed_count'],
            'totalCount': session['total_count'],
            'error': session['error']
        }

        logger.debug(
            f'Status for session {session_id}: {session["status"]} - {session["progress"]}%')

        return jsonify(response), 200

    except Exception as e:
        logger.error(
            f'Failed to get status for session {session_id}: {str(e)}', exc_info=True)
        return jsonify({
            'error': 'Failed to retrieve status',
            'message': f'An unexpected error occurred: {str(e)}'
        }), 500


@api_blueprint.route('/results/<session_id>', methods=['GET'])
def get_results(session_id):
    """
    Get screening results for a completed session.
    Endpoint: GET /api/results/:sessionId

    Returns:
    - 200: Screening results with ranked candidates
    - 400: Session not completed
    - 404: Session not found
    - 500: Server error
    """
    logger.info(f'Results endpoint called for session: {session_id}')

    try:
        # Retrieve session from storage
        session_manager = current_app.session_manager
        session = session_manager.get_session(session_id)

        if not session:
            logger.warning(f'Session not found: {session_id}')
            return jsonify({
                'error': 'Session not found',
                'message': f'No session found with ID: {session_id}'
            }), 404

        # Validate session is completed
        if session['status'] != 'completed':
            logger.warning(
                f'Session {session_id} is not completed. Status: {session["status"]}')
            return jsonify(format_error_response(
                'Session not completed',
                [f'Session status is "{session["status"]}". Results are only available for completed sessions.']
            )), 400

        # Get results from session
        results = session.get('results')
        if not results:
            logger.error(
                f'Session {session_id} is marked completed but has no results')
            return jsonify(format_error_response(
                'Results not available',
                ['Session is completed but results data is missing']
            )), 500

        # Serialize ranked candidates to JSON
        from api.serializers import serialize_ranked_candidate

        serialized_candidates = [
            serialize_ranked_candidate(candidate)
            for candidate in results
        ]

        logger.info(
            f'Returning {len(serialized_candidates)} candidates for session {session_id}')

        # Return results response
        return jsonify({
            'sessionId': session_id,
            'candidates': serialized_candidates
        }), 200

    except Exception as e:
        logger.error(
            f'Failed to get results for session {session_id}: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to retrieve results',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/export/<session_id>', methods=['GET'])
def export_results(session_id):
    """
    Export screening results as CSV.
    Endpoint: GET /api/export/:sessionId

    Returns:
    - 200: CSV file download
    - 400: Session not completed
    - 404: Session not found
    - 500: Server error
    """
    logger.info(f'Export endpoint called for session: {session_id}')

    try:
        # Retrieve session from storage
        session_manager = current_app.session_manager
        session = session_manager.get_session(session_id)

        if not session:
            logger.warning(f'Session not found: {session_id}')
            return jsonify({
                'error': 'Session not found',
                'message': f'No session found with ID: {session_id}'
            }), 404

        # Validate session is completed
        if session['status'] != 'completed':
            logger.warning(
                f'Session {session_id} is not completed. Status: {session["status"]}')
            return jsonify(format_error_response(
                'Session not completed',
                [f'Session status is "{session["status"]}". Export is only available for completed sessions.']
            )), 400

        # Get results from session
        results = session.get('results')
        if not results:
            logger.error(
                f'Session {session_id} is marked completed but has no results')
            return jsonify(format_error_response(
                'Results not available',
                ['Session is completed but results data is missing']
            )), 500

        # Generate CSV from ranked candidates
        from api.serializers import generate_csv_from_candidates, generate_csv_filename
        from flask import Response

        csv_content = generate_csv_from_candidates(results)
        filename = generate_csv_filename()

        logger.info(
            f'Generated CSV export for session {session_id}: {filename}')

        # Create response with CSV content
        response = Response(
            csv_content,
            mimetype='text/csv',
            headers={
                'Content-Disposition': f'attachment; filename="{filename}"'
            }
        )

        return response, 200

    except Exception as e:
        logger.error(
            f'Failed to export results for session {session_id}: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to export results',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/synonyms', methods=['GET'])
def get_synonyms():
    """
    Get current synonym mappings.
    Endpoint: GET /api/synonyms

    Returns:
    - 200: Synonym mappings
    - 500: Server error
    """
    logger.info('Get synonyms endpoint called')

    try:
        from src.synonym_manager import SynonymManager
        import json
        from pathlib import Path

        # Load synonyms from file
        synonyms_path = Path('data/synonyms.json')
        if not synonyms_path.exists():
            logger.warning(f'Synonyms file not found: {synonyms_path}')
            return jsonify({
                'synonym_groups': []
            }), 200

        with open(synonyms_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        logger.info(
            f'Retrieved {len(data.get("synonym_groups", []))} synonym groups')
        return jsonify(data), 200

    except Exception as e:
        logger.error(f'Failed to get synonyms: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to retrieve synonyms',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/synonyms', methods=['PUT'])
def update_synonyms():
    """
    Update synonym mappings.
    Endpoint: PUT /api/synonyms

    Accepts JSON body with:
    - primary: string (required) - primary skill name
    - synonyms: array of strings (required) - synonym variations

    Returns:
    - 200: Synonym group updated successfully
    - 400: Validation error
    - 500: Server error
    """
    logger.info('Update synonyms endpoint called')

    try:
        # Get request data
        data = request.get_json()

        if not data:
            return jsonify(format_error_response(
                'Validation failed',
                ['Request body is required']
            )), 400

        if 'primary' not in data:
            return jsonify(format_error_response(
                'Validation failed',
                ['Primary skill is required']
            )), 400

        if 'synonyms' not in data:
            return jsonify(format_error_response(
                'Validation failed',
                ['Synonyms array is required']
            )), 400

        primary = data['primary']
        synonyms = data['synonyms']

        # Validate types
        if not isinstance(primary, str) or not primary.strip():
            return jsonify(format_error_response(
                'Validation failed',
                ['Primary skill must be a non-empty string']
            )), 400

        if not isinstance(synonyms, list):
            return jsonify(format_error_response(
                'Validation failed',
                ['Synonyms must be an array']
            )), 400

        # Validate synonyms array
        for synonym in synonyms:
            if not isinstance(synonym, str) or not synonym.strip():
                return jsonify(format_error_response(
                    'Validation failed',
                    ['All synonyms must be non-empty strings']
                )), 400

        # Load existing synonyms
        import json
        from pathlib import Path

        synonyms_path = Path('data/synonyms.json')
        if synonyms_path.exists():
            with open(synonyms_path, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
        else:
            existing_data = {'synonym_groups': []}

        # Find and update or add synonym group
        synonym_groups = existing_data.get('synonym_groups', [])
        primary_lower = primary.lower()
        found = False

        for group in synonym_groups:
            if group.get('primary', '').lower() == primary_lower:
                group['synonyms'] = synonyms
                found = True
                logger.info(f'Updated synonym group for: {primary}')
                break

        if not found:
            synonym_groups.append({
                'primary': primary,
                'synonyms': synonyms
            })
            logger.info(f'Added new synonym group for: {primary}')

        existing_data['synonym_groups'] = synonym_groups

        # Save updated synonyms
        with open(synonyms_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2, ensure_ascii=False)

        # Reload synonyms in SynonymManager (if it's being used)
        from src.synonym_manager import SynonymManager
        import time

        reload_start = time.time()
        synonym_manager = SynonymManager()
        synonym_manager.reload_synonyms()
        reload_time = time.time() - reload_start

        logger.info(
            f"Synonym configuration updated and reloaded in {reload_time:.3f}s. "
            f"Primary: '{primary}', Synonyms: {len(synonyms)}"
        )

        return jsonify({
            'message': 'Synonym group updated successfully',
            'primary': primary,
            'synonyms': synonyms
        }), 200

    except Exception as e:
        logger.error(f'Failed to update synonyms: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to update synonyms',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/weights', methods=['GET'])
def get_weights():
    """
    Get default importance weights.
    Endpoint: GET /api/weights

    Returns:
    - 200: Default importance weights
    - 500: Server error
    """
    logger.info('Get weights endpoint called')

    try:
        import json
        from pathlib import Path

        # Load weights from file
        weights_path = Path('data/default_weights.json')
        if not weights_path.exists():
            logger.warning(f'Weights file not found: {weights_path}')
            return jsonify({
                'skill_weights': {}
            }), 200

        with open(weights_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        logger.info(
            f'Retrieved {len(data.get("skill_weights", {}))} default weights')
        return jsonify(data), 200

    except Exception as e:
        logger.error(f'Failed to get weights: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to retrieve weights',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.route('/weights', methods=['PUT'])
def update_weights():
    """
    Update default importance weights.
    Endpoint: PUT /api/weights

    Accepts JSON body with:
    - skill: string (required) - skill name
    - weight: number (required) - importance weight (0.0-1.0)

    Returns:
    - 200: Weight updated successfully
    - 400: Validation error
    - 500: Server error
    """
    logger.info('Update weights endpoint called')

    try:
        # Get request data
        data = request.get_json()

        if not data:
            return jsonify(format_error_response(
                'Validation failed',
                ['Request body is required']
            )), 400

        if 'skill' not in data:
            return jsonify(format_error_response(
                'Validation failed',
                ['Skill name is required']
            )), 400

        if 'weight' not in data:
            return jsonify(format_error_response(
                'Validation failed',
                ['Weight value is required']
            )), 400

        skill = data['skill']
        weight = data['weight']

        # Validate types
        if not isinstance(skill, str) or not skill.strip():
            return jsonify(format_error_response(
                'Validation failed',
                ['Skill must be a non-empty string']
            )), 400

        if not isinstance(weight, (int, float)):
            return jsonify(format_error_response(
                'Validation failed',
                ['Weight must be a number']
            )), 400

        # Validate weight range
        if weight < 0.0 or weight > 1.0:
            return jsonify(format_error_response(
                'Validation failed',
                ['Weight must be between 0.0 and 1.0']
            )), 400

        # Load existing weights
        import json
        from pathlib import Path

        weights_path = Path('data/default_weights.json')
        if weights_path.exists():
            with open(weights_path, 'r', encoding='utf-8') as f:
                existing_data = json.load(f)
        else:
            existing_data = {'skill_weights': {}}

        # Update weight
        skill_weights = existing_data.get('skill_weights', {})
        skill_weights[skill] = weight
        existing_data['skill_weights'] = skill_weights

        # Save updated weights
        with open(weights_path, 'w', encoding='utf-8') as f:
            json.dump(existing_data, f, indent=2, ensure_ascii=False)

        logger.info(f'Updated weight for skill "{skill}": {weight}')

        return jsonify({
            'message': 'Weight updated successfully',
            'skill': skill,
            'weight': weight
        }), 200

    except Exception as e:
        logger.error(f'Failed to update weights: {str(e)}', exc_info=True)
        return jsonify(format_error_response(
            'Failed to update weights',
            [f'An unexpected error occurred: {str(e)}']
        )), 500


@api_blueprint.errorhandler(404)
def not_found(error):
    """Handle 404 errors."""
    return jsonify({
        'error': 'Not found',
        'message': 'The requested resource was not found'
    }), 404


@api_blueprint.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    logger.error(f'Internal server error: {error}')
    return jsonify({
        'error': 'Internal server error',
        'message': 'An unexpected error occurred'
    }), 500
