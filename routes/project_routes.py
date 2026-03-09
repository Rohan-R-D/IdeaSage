"""
Project Routes for SmartSage

Handles project detail pages and project interactions.
"""

from flask import Blueprint, redirect, url_for, render_template, flash, session, request
import json

from services.ai_service import generate_project_details
from database.db import (
    get_project_by_id,
    get_projects_by_domain_and_tags,
    record_interaction,
    increment_project_views,
    add_task,
    update_project_full_json,
)

# Create blueprint
project_bp = Blueprint('project', __name__)


@project_bp.route('/project/<int:proj_id>')
def project_detail(proj_id):
    """
    Display full project details.
    
    If full_json_output is empty in the database, generate it on-demand.
    """
    proj = get_project_by_id(proj_id)
    if not proj:
        flash('Project not found.', 'danger')
        return redirect(url_for('core.dashboard'))

    # Try to load existing full JSON output
    proj_json = {}
    needs_details = False
    
    if proj['full_json_output']:
        try:
            proj_json = json.loads(proj['full_json_output'])
            # Check if we have detailed sections
            needs_details = 'sections' not in proj_json or not proj_json.get('sections')
        except Exception as e:
            print(f"Error parsing project JSON: {e}")
            needs_details = True
            proj_json = {}
    else:
        needs_details = True

    # Generate details if needed
    if needs_details:
        print(f"Generating details for project: {proj['project_title']}")
        response = generate_project_details(proj['project_title'])

        if response.get('status') == 'success':
            details_data = response.get('data', {})
            
            # Merge details with existing summary data
            if proj_json:
                # Keep existing summary data and add sections
                proj_json['sections'] = details_data.get('sections', {})
            else:
                # No existing data, use generated data
                proj_json = details_data
                # Add basic fields if missing
                if 'summary' not in proj_json:
                    proj_json['summary'] = 'Detailed project information generated on demand.'
                if 'tags' not in proj_json:
                    try:
                        proj_json['tags'] = json.loads(proj.get('tags', '[]'))
                    except:
                        proj_json['tags'] = []
            
            # Save the updated JSON to database
            full_json_str = json.dumps(proj_json)
            update_project_full_json(proj_id, full_json_str)
        else:
            error_msg = response.get('message', 'Failed to generate project details')
            flash(f"Error generating project details: {error_msg}", "warning")
            # Still show basic project info
            if not proj_json:
                proj_json = {
                    'title': proj.get('project_title', 'Project Details'),
                    'summary': 'Project details could not be generated.',
                    'tags': [],
                    'sections': {}
                }

    # Increment view count
    try:
        increment_project_views(proj_id)
    except Exception as e:
        print(f"Error incrementing project views: {e}")

    # Record interaction if user is logged in
    if 'user_email' in session:
        try:
            record_interaction(session['user_email'], proj_id, 'click')
        except Exception as e:
            print(f"Error recording interaction: {e}")

    return render_template('project_detail.html', project=proj_json)


@project_bp.route('/add-to-kanban', methods=['POST'])
def add_to_kanban():
    """
    Add a project to the user's Kanban board.
    """
    if 'user_email' not in session:
        flash('Please login or generate projects first.', 'warning')
        return redirect(url_for('generate.generate'))

    project_id = request.form.get('project_id')
    if project_id:
        try:
            add_task(session['user_email'], project_id)
            flash('Added to Kanban', 'success')
        except Exception as e:
            print(f"Error adding to kanban: {e}")
            flash('Error adding to Kanban', 'danger')

    return redirect(request.referrer or url_for('core.dashboard'))
