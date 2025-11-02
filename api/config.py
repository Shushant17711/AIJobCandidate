"""
Configuration settings for Flask API application.
"""

import os
from datetime import timedelta


class Config:
    """Base configuration class."""

    # Flask settings
    SECRET_KEY = os.environ.get(
        'SECRET_KEY') or 'dev-secret-key-change-in-production'

    # CORS settings
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')

    # File upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(
        os.path.dirname(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max file size
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}
    MIN_RESUME_COUNT = 3

    # Session settings
    SESSION_MAX_AGE = 3600  # 1 hour in seconds

    # Logging settings
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')

    @staticmethod
    def init_app(app):
        """Initialize application with this config."""
        # Create upload folder if it doesn't exist
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    LOG_LEVEL = os.environ.get('LOG_LEVEL', 'WARNING')

    # Override CORS for production - must be set via environment variable
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '').split(',')

    # Production secret key must be set
    SECRET_KEY = os.environ.get('SECRET_KEY')

    # Production upload folder
    UPLOAD_FOLDER = os.environ.get(
        'UPLOAD_FOLDER',
        os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
    )

    @classmethod
    def init_app(cls, app):
        """Initialize production app with validation."""
        Config.init_app(app)

        # Validate required production settings
        if not cls.SECRET_KEY:
            raise ValueError(
                'SECRET_KEY environment variable must be set in production')

        if not cls.CORS_ORIGINS or cls.CORS_ORIGINS == ['']:
            raise ValueError(
                'CORS_ORIGINS environment variable must be set in production')

        app.logger.info(
            f'Production app initialized with CORS origins: {cls.CORS_ORIGINS}')


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    LOG_LEVEL = 'DEBUG'
    UPLOAD_FOLDER = os.path.join(os.path.dirname(
        os.path.dirname(__file__)), 'test_uploads')


# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
