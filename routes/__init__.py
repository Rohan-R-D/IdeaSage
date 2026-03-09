"""
Routes package for SmartSage

Centralized blueprint registration.
"""

from routes.generate_routes import generate_bp
from routes.project_routes import project_bp
from routes.profile_routes import profile_bp
from routes.api_routes import api_bp


def register_blueprints(app):
    """
    Register all blueprints with the Flask app.
    """
    app.register_blueprint(generate_bp)
    app.register_blueprint(project_bp)
    app.register_blueprint(profile_bp, name='core')
    app.register_blueprint(api_bp)
