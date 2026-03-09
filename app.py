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
app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY

# Initialize database on startup
with app.app_context():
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


if __name__ == '__main__':
    app.run(debug=True)
