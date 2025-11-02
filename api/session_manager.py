"""
Session management for tracking screening sessions and their state.
Implements in-memory storage with automatic cleanup of expired sessions.
"""

import os
import uuid
import shutil
import threading
import time
from datetime import datetime, timedelta
from typing import Dict, Optional, Any
import logging

logger = logging.getLogger(__name__)


class SessionManager:
    """
    Manages screening sessions with in-memory storage.
    Handles file storage, progress tracking, and session lifecycle.
    """

    def __init__(self, upload_folder: str, max_age_seconds: int = 3600):
        """
        Initialize session manager.

        Args:
            upload_folder: Base directory for file uploads
            max_age_seconds: Maximum age of sessions before cleanup (default 1 hour)
        """
        self.upload_folder = upload_folder
        self.max_age_seconds = max_age_seconds
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()

        # Ensure upload folder exists
        os.makedirs(upload_folder, exist_ok=True)

        # Start cleanup thread
        self._start_cleanup_thread()

        logger.info(
            f'SessionManager initialized with upload folder: {upload_folder}')

    def create_session(self) -> str:
        """
        Create a new screening session.

        Returns:
            Unique session ID
        """
        session_id = str(uuid.uuid4())

        with self._lock:
            self.sessions[session_id] = {
                'session_id': session_id,
                'status': 'created',
                'files': {
                    'job_description': None,
                    'resumes': []
                },
                'progress': 0,
                'current_step': None,
                'current_resume': None,
                'processed_count': 0,
                'total_count': 0,
                'results': None,
                'error': None,
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }

        # Create session directory
        session_dir = self._get_session_dir(session_id)
        os.makedirs(session_dir, exist_ok=True)

        logger.info(f'Created session: {session_id}')
        return session_id

    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve session data.

        Args:
            session_id: Session identifier

        Returns:
            Session data dictionary or None if not found
        """
        with self._lock:
            return self.sessions.get(session_id)

    def update_session(self, session_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update session data.

        Args:
            session_id: Session identifier
            updates: Dictionary of fields to update

        Returns:
            True if successful, False if session not found
        """
        with self._lock:
            if session_id not in self.sessions:
                logger.warning(
                    f'Attempted to update non-existent session: {session_id}')
                return False

            self.sessions[session_id].update(updates)
            self.sessions[session_id]['updated_at'] = datetime.utcnow(
            ).isoformat()

        return True

    def store_files(self, session_id: str, job_description_path: str, resume_paths: list) -> bool:
        """
        Store file paths in session.

        Args:
            session_id: Session identifier
            job_description_path: Path to job description file
            resume_paths: List of paths to resume files

        Returns:
            True if successful, False if session not found
        """
        return self.update_session(session_id, {
            'files': {
                'job_description': job_description_path,
                'resumes': resume_paths
            },
            'total_count': len(resume_paths)
        })

    def update_progress(self, session_id: str, progress: int, current_step: str,
                        current_resume: str = None, processed_count: int = None) -> bool:
        """
        Update processing progress for a session.

        Args:
            session_id: Session identifier
            progress: Progress percentage (0-100)
            current_step: Description of current processing step
            current_resume: Name of resume being processed (optional)
            processed_count: Number of resumes processed (optional)

        Returns:
            True if successful, False if session not found
        """
        updates = {
            'progress': progress,
            'current_step': current_step
        }

        if current_resume is not None:
            updates['current_resume'] = current_resume

        if processed_count is not None:
            updates['processed_count'] = processed_count

        return self.update_session(session_id, updates)

    def set_results(self, session_id: str, results: Any) -> bool:
        """
        Store screening results for a session.

        Args:
            session_id: Session identifier
            results: Screening results data

        Returns:
            True if successful, False if session not found
        """
        return self.update_session(session_id, {
            'status': 'completed',
            'progress': 100,
            'results': results
        })

    def set_error(self, session_id: str, error: str) -> bool:
        """
        Mark session as failed with error message.

        Args:
            session_id: Session identifier
            error: Error message

        Returns:
            True if successful, False if session not found
        """
        return self.update_session(session_id, {
            'status': 'error',
            'error': error
        })

    def delete_session(self, session_id: str) -> bool:
        """
        Delete a session and its associated files.

        Args:
            session_id: Session identifier

        Returns:
            True if successful, False if session not found
        """
        with self._lock:
            if session_id not in self.sessions:
                logger.warning(
                    f'Cannot delete session {session_id}: session not found')
                return False

            del self.sessions[session_id]

        # Delete session directory and count files
        session_dir = self._get_session_dir(session_id)
        if os.path.exists(session_dir):
            try:
                # Count files before deletion for logging
                file_count = sum(len(files)
                                 for _, _, files in os.walk(session_dir))

                shutil.rmtree(session_dir)
                logger.info(
                    f'Deleted session directory: {session_dir} '
                    f'({file_count} files removed)'
                )
            except Exception as e:
                logger.error(
                    f'Failed to delete session directory {session_dir}: {e}',
                    exc_info=True
                )
                return False
        else:
            logger.debug(f'Session directory does not exist: {session_dir}')

        logger.info(f'Deleted session: {session_id}')
        return True

    def _get_session_dir(self, session_id: str) -> str:
        """
        Get the directory path for a session's files.

        Args:
            session_id: Session identifier

        Returns:
            Path to session directory
        """
        return os.path.join(self.upload_folder, session_id)

    def get_session_file_path(self, session_id: str, filename: str) -> str:
        """
        Get the full path for a file in a session.

        Args:
            session_id: Session identifier
            filename: Name of the file

        Returns:
            Full path to the file
        """
        return os.path.join(self._get_session_dir(session_id), filename)

    def _start_cleanup_thread(self):
        """Start background thread for cleaning up expired sessions."""
        def cleanup_worker():
            while True:
                time.sleep(300)  # Run every 5 minutes
                self._cleanup_expired_sessions()

        cleanup_thread = threading.Thread(target=cleanup_worker, daemon=True)
        cleanup_thread.start()
        logger.info('Session cleanup thread started')

    def _cleanup_expired_sessions(self):
        """Remove sessions older than max_age_seconds."""
        now = datetime.utcnow()
        expired_sessions = []

        logger.debug('Starting session cleanup check')

        with self._lock:
            total_sessions = len(self.sessions)
            for session_id, session_data in self.sessions.items():
                created_at = datetime.fromisoformat(session_data['created_at'])
                age = (now - created_at).total_seconds()

                if age > self.max_age_seconds:
                    expired_sessions.append((session_id, age, session_data))

        # Delete expired sessions (outside lock to avoid blocking)
        deleted_count = 0
        failed_count = 0

        for session_id, age, session_data in expired_sessions:
            age_minutes = int(age / 60)
            status = session_data.get('status', 'unknown')

            logger.info(
                f'Cleaning up expired session: {session_id} '
                f'(age: {age_minutes} minutes, status: {status})'
            )

            if self.delete_session(session_id):
                deleted_count += 1
                logger.info(
                    f'Successfully deleted session {session_id} and associated files'
                )
            else:
                failed_count += 1
                logger.error(
                    f'Failed to delete session {session_id}'
                )

        if expired_sessions:
            logger.info(
                f'Session cleanup completed: {deleted_count} sessions deleted, '
                f'{failed_count} failed, {total_sessions - deleted_count} sessions remaining'
            )
        else:
            logger.debug(
                f'No expired sessions found ({total_sessions} active sessions)')
