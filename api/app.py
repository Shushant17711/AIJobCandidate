"""
Flask API application for Resume Screening Web UI.
Provides REST endpoints for file upload, screening process, and results retrieval.
"""

import os
import logging
from flask import Flask
from flask_cors import CORS
from api.config import Config
from api.session_manager import SessionManager
from api.routes import api_blueprint


def create_app(config_class=Config):
    """
    Application factory for creating Flask app instance.

    Args:
        config_class: Configuration class to use

    Returns:
        Configured Flask application
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Configure CORS
    CORS(app, resources={
        r"/api/*": {
            "origins": app.config['CORS_ORIGINS'],
            "methods": ["GET", "POST", "OPTIONS"],
            "allow_headers": ["Content-Type"]
        }
    })

    # Configure logging
    configure_logging(app)

    # Initialize session manager
    app.session_manager = SessionManager(
        upload_folder=app.config['UPLOAD_FOLDER'],
        max_age_seconds=app.config['SESSION_MAX_AGE']
    )

    # Register blueprints
    app.register_blueprint(api_blueprint, url_prefix='/api')

    # Health check endpoint
    @app.route('/health')
    def health_check():
        return {'status': 'healthy'}, 200

    app.logger.info('Flask API application initialized')

    return app


def configure_logging(app):
    """
    Configure application logging.

    Args:
        app: Flask application instance
    """
    log_level = getattr(logging, app.config['LOG_LEVEL'])

    # Configure root logger
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # Set Flask app logger level
    app.logger.setLevel(log_level)

    # Reduce noise from werkzeug
    logging.getLogger('werkzeug').setLevel(logging.WARNING)


if __name__ == '__main__':
    app = create_app()
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
