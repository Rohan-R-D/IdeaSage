<<<<<<< HEAD
"""
SmartSage Flask Application

Main application file that initializes Flask, database, and registers blueprints.
"""

from flask import Flask
import os
from config import Config
from database.db import init_db, recover_database
from routes import register_blueprints

# Create Flask app
=======
from flask import Flask, render_template, request, redirect, url_for, flash
import json
import os
from config import Config
from services.gemini_service import generate_projects
from database.db import init_db, save_result, get_history_by_email

>>>>>>> 123954ae025f9cc16633fe3d4b756db2bc86266e
app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

# Initialize database on startup
with app.app_context():
<<<<<<< HEAD
    print("Initializing database...")
    try:
        # Only attempt recovery if there are signs of database issues
        db_path = Config.DB_PATH
        if os.path.exists(db_path + '-journal'):
            print("Database journal file detected, attempting recovery...")
            recover_database()
        else:
            print("Database appears clean, skipping recovery.")

        init_db()
        print("Database initialized successfully.")
    except Exception as e:
        print("Database initialization error:", e)
        # Continue with app startup even if database init fails
        print("Continuing with app startup...")

# Register all blueprints
register_blueprints(app)

=======
    init_db()

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            # Collect form data
            profile_data = {
                'name': request.form.get('name'),
                'email': request.form.get('email'),
                'level': request.form.get('level'),
                'ptype': request.form.get('ptype'),
                'domain': request.form.get('domain'),
                'skills': request.form.get('skills'),
                'experience': request.form.get('experience'),
                'time': request.form.get('time'),
                'team': request.form.get('team'),
                'goal': request.form.get('goal')
            }

            # Validate required fields
            for key, value in profile_data.items():
                if not value:
                    flash(f"Error: {key.replace('_', ' ').title()} is required.", "danger")
                    return redirect(url_for('index'))

            # Generate projects
            raw_response = generate_projects(profile_data)
            
            if not raw_response:
                flash("Error: Failed to generate projects. Please try again.", "danger")
                return redirect(url_for('index'))

            # Clean the response to ensure it's valid JSON
            cleaned_response = raw_response.strip()
            if cleaned_response.startswith('```json'):
                cleaned_response = cleaned_response[7:]
            if cleaned_response.endswith('```'):
                cleaned_response = cleaned_response[:-3]
            
            cleaned_response = cleaned_response.strip()

            try:
                projects = json.loads(cleaned_response)
            except json.JSONDecodeError as e:
                print(f"JSON Decode Error: {e}")
                print(f"Raw Response: {raw_response}")
                flash("Error: Failed to parse AI response. Please try again.", "danger")
                return redirect(url_for('index'))

            # Save to database
            save_result(
                profile_data['name'],
                profile_data['email'],
                profile_data['domain'],
                profile_data['skills'],
                profile_data['time'],
                cleaned_response # Store the JSON string
            )

            return render_template('result.html', projects=projects)

        except Exception as e:
            print(f"Unexpected Error: {e}")
            flash("An unexpected error occurred. Please try again.", "danger")
            return redirect(url_for('index'))

    return render_template('index.html')

@app.route('/history', methods=['GET', 'POST'])
def history():
    history_items = []
    if request.method == 'POST':
        email = request.form.get('email')
        if email:
            raw_history = get_history_by_email(email)
            
            # Process history items to possibly parse JSON for display, 
            # or just keep as is. For the simple view, we pass the raw object.
            # In a real app, you might want to parse 'generated_output' here 
            # to display titles in the accordion header.
            history_items = raw_history
            
    return render_template('history.html', history_items=history_items)
>>>>>>> 123954ae025f9cc16633fe3d4b756db2bc86266e

if __name__ == '__main__':
    app.run(debug=True)
