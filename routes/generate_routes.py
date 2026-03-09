"""
Generate Routes for SmartSage

Handles project generation endpoints.
"""

from flask import Blueprint, request, redirect, url_for, render_template, flash, session, jsonify
import json

from services.ai_service import generate_project_summaries
from database.db import save_result, save_projects, recover_database

# Create blueprint
generate_bp = Blueprint('generate', __name__)


@generate_bp.route('/generate', methods=['GET', 'POST'])
def generate():
    """
    Generate projects based on user profile.
    
    GET: Display the generate form
    POST: Process form submission and generate projects
    """
    if request.method == 'POST':
        try:
            # Extract profile data from form
            profile_data = {
                'name': request.form.get('name'),
                'email': request.form.get('email'),
                'phone': request.form.get('phone'),
                'level': request.form.get('level'),
                'ptype': request.form.get('ptype'),
                'domain': request.form.get('domain'),
                'skills': request.form.get('skills'),
                'experience': request.form.get('experience'),
                'time': request.form.get('time'),
                'team': request.form.get('team'),
                'goal': request.form.get('goal'),
                'project_count': int(request.form.get('project_count', 3))
            }

            # Validate project count is within allowed range (1-7)
            if profile_data['project_count'] < 1:
                profile_data['project_count'] = 1
            elif profile_data['project_count'] > 7:
                profile_data['project_count'] = 7

            # Validate required fields (phone is optional)
            for key, value in profile_data.items():
                if key == 'phone':
                    continue
                if not value:
                    flash(f"Error: {key.replace('_', ' ').title()} is required.", "danger")
                    return redirect(url_for('generate.generate'))

            # Call AI service to generate project summaries
            response = generate_project_summaries(profile_data, profile_data['project_count'])

            # Handle API response
            if response.get('status') != 'success':
                error_msg = response.get('message', 'Unknown error occurred')
                flash(f"Error: {error_msg}", "danger")
                return redirect(url_for('generate.generate'))

            # Extract validated project data from response
            projects_data = response.get('data')
            if not projects_data or not isinstance(projects_data, list):
                flash("Error: No project data received from AI.", "danger")
                return redirect(url_for('generate.generate'))

            # Save user profile and history
            try:
                user_id = save_result(profile_data, json.dumps(projects_data))
            except Exception as db_error:
                print(f"Database error during save_result: {db_error}")
                # Attempt database recovery
                if "database is locked" in str(db_error).lower():
                    print("Attempting database recovery...")
                    if recover_database():
                        try:
                            user_id = save_result(profile_data, json.dumps(projects_data))
                        except Exception as retry_error:
                            print(f"Retry failed: {retry_error}")
                            flash("Database temporarily unavailable. Please try again in a moment.", "danger")
                            return redirect(url_for('generate.generate'))
                    else:
                        flash("Database error occurred. Please try again later.", "danger")
                        return redirect(url_for('generate.generate'))
                else:
                    flash("An error occurred while saving your profile. Please try again.", "danger")
                    return redirect(url_for('generate.generate'))

            # Save projects to database and get them back with database IDs
            try:
                projects = save_projects(profile_data['email'], projects_data)
            except Exception as db_error:
                print(f"Database error during save_projects: {db_error}")
                # Attempt database recovery
                if "database is locked" in str(db_error).lower():
                    print("Attempting database recovery...")
                    if recover_database():
                        try:
                            projects = save_projects(profile_data['email'], projects_data)
                        except Exception as retry_error:
                            print(f"Retry failed: {retry_error}")
                            flash("Database temporarily unavailable. Please try again in a moment.", "danger")
                            return redirect(url_for('generate.generate'))
                    else:
                        flash("Database error occurred. Please try again later.", "danger")
                        return redirect(url_for('generate.generate'))
                else:
                    flash("An error occurred while saving your projects. Please try again.", "danger")
                    return redirect(url_for('generate.generate'))

            # Set session for navigation
            session['user_email'] = profile_data['email']
            session['user_name'] = profile_data['name']
            session['user_level'] = profile_data['level']
            session['user_domain'] = profile_data['domain']

            return render_template('result.html', projects=projects)

        except Exception as e:
            print(f"Unexpected Error: {e}")
            flash("An unexpected error occurred. Please try again.", "danger")
            return redirect(url_for('generate.generate'))

    return render_template('generate.html')
