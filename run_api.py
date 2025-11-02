"""
Entry point for running the Flask API server.
"""

import os
from api.app import create_app
from api.config import config

# Get environment (default to development)
env = os.environ.get('FLASK_ENV', 'development')
config_class = config.get(env, config['default'])

# Create application
app = create_app(config_class)

if __name__ == '__main__':
    # Run development server
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG']
    )
