"""
API Routes for SmartSage

Handles API endpoints for recommendations and interactions.
"""

from flask import Blueprint, request, jsonify
from services.recommendation_service import (
    get_personalized_recommendations,
    get_trending_recommendations,
    get_similar_to_recent,
    record_project_interaction,
)

# Create blueprint
api_bp = Blueprint('api', __name__, url_prefix='/api')


@api_bp.route('/recommendations', methods=['GET'])
def get_recommendations():
    """
    Get personalized recommendations for a user.

    Query params:
    - email: user email (required)

    Response: {
        "status": "success",
        "personalized": [projects],
        "trending": [projects],
        "similar_to_recent": [projects]
    }
    """
    user_email = request.args.get('email')

    if not user_email:
        return jsonify({'error': 'email parameter required'}), 400

    try:
        personalized = get_personalized_recommendations(user_email, limit=5)
        trending = get_trending_recommendations(limit=5)
        similar = get_similar_to_recent(user_email, limit=5)

        return jsonify({
            'status': 'success',
            'personalized': personalized,
            'trending': trending,
            'similar_to_recent': similar
        })
    except Exception as e:
        print(f"Error in get_recommendations: {e}")
        return jsonify({'error': 'Failed to fetch recommendations'}), 500


@api_bp.route('/record-interaction', methods=['POST'])
def api_record_interaction():
    """
    Record a user interaction with a project.

    Body: {
        "email": user_email,
        "project_id": project_id,
        "interaction_type": "search|click|save"
    }
    """
    data = request.get_json()
    user_email = data.get('email')
    project_id = data.get('project_id')
    interaction_type = data.get('interaction_type')

    if not all([user_email, project_id, interaction_type]):
        return jsonify({'error': 'Missing required fields'}), 400

    if interaction_type not in ['search', 'click', 'save']:
        return jsonify({'error': 'Invalid interaction_type'}), 400

    try:
        record_project_interaction(user_email, project_id, interaction_type)
        return jsonify({'status': 'success', 'message': 'Interaction recorded'})
    except Exception as e:
        print(f"Error recording interaction: {e}")
        return jsonify({'error': 'Failed to record interaction'}), 500
