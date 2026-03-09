import sqlite3
<<<<<<< HEAD
import json
from datetime import datetime
from config import Config
from contextlib import contextmanager

@contextmanager
def get_db_connection():
     """Context manager for database connections to ensure proper cleanup.

     Each connection is initialized with a set of PRAGMA directives that
     improve concurrency and performance (journal_mode=WAL, foreign_keys,
     synchronous, cache_size, temp_store, etc.). This ensures every consumer
     of the database benefits from the same configuration without having to
     remember to apply them manually.
     """
     conn = None
     try:
         conn = sqlite3.connect(Config.DB_PATH, timeout=30.0, check_same_thread=False)
         conn.row_factory = sqlite3.Row

         # apply pragmas for better concurrency and performance
         # WAL allows readers to operate without blocking writers
         conn.execute("PRAGMA journal_mode=WAL;")
         # normal synchronous for a good tradeoff between safety and speed
         conn.execute("PRAGMA synchronous=NORMAL;")
         # enforce foreign key constraints
         conn.execute("PRAGMA foreign_keys=ON;")
         # keep temp tables in memory
         conn.execute("PRAGMA temp_store=MEMORY;")
         # reduce cache size to limit memory (negative means KB)
         conn.execute("PRAGMA cache_size=-8000;")

         # hand control back to caller with fully-configured connection
         yield conn
     except Exception as e:
         if conn:
             try:
                 conn.rollback()
             except sqlite3.OperationalError:
                 pass
         print("Database error:", e)
         raise
     finally:
         if conn:
             try:
                 conn.close()
             except Exception:
                 pass

def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Set a timeout to handle concurrent write contention gracefully
        conn.execute("PRAGMA busy_timeout=5000;")

        # Users table with additional profile columns
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT,
                level TEXT,
                domain TEXT
            )
        ''')

        # History table remains for searching projects
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                domain TEXT,
                skills TEXT,
                time TEXT,
                generated_output TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')

        # Projects table stores each individual suggested project
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT NOT NULL,
                project_title TEXT,
                full_json_output TEXT,
                domain TEXT,
                tags TEXT,
                views INTEGER DEFAULT 0,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # User Preferences table for tracking domain interests
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT NOT NULL UNIQUE,
                domain TEXT NOT NULL,
                score INTEGER DEFAULT 0,
                last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Project Interactions table for tracking user engagement
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS project_interactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT NOT NULL,
                project_id INTEGER,
                interaction_type TEXT CHECK(interaction_type IN ('search', 'click', 'save')) NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        ''')

        # Tasks table for Kanban
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_email TEXT NOT NULL,
                project_id INTEGER,
                task_name TEXT,
                status TEXT CHECK(status IN ('todo','progress','done')) DEFAULT 'todo',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (project_id) REFERENCES projects (id)
            )
        ''')

        # In case older database already exists without the new columns, add them silently
        cursor.execute("PRAGMA table_info(users)")
        existing_cols = [row[1] for row in cursor.fetchall()]
        for col in ["phone", "level", "domain"]:
            if col not in existing_cols:
                cursor.execute(f"ALTER TABLE users ADD COLUMN {col} TEXT")

        # Add domain, tags, views columns to projects if missing
        cursor.execute("PRAGMA table_info(projects)")
        existing_proj_cols = [row[1] for row in cursor.fetchall()]
        for col in ["domain", "tags", "views"]:
            if col not in existing_proj_cols:
                if col == "views":
                    cursor.execute(f"ALTER TABLE projects ADD COLUMN {col} INTEGER DEFAULT 0")
                else:
                    cursor.execute(f"ALTER TABLE projects ADD COLUMN {col} TEXT")

        conn.commit()

def save_result(profile_data, generated_output):
    """Save user profile, history entry, and return user_id."""
    with get_db_connection() as conn:
        cursor = conn.cursor()

        # Upsert user profile
        cursor.execute('SELECT id FROM users WHERE email = ?', (profile_data['email'],))
        user = cursor.fetchone()
        if user:
            user_id = user['id']
            cursor.execute(
                '''UPDATE users SET name = ?, phone = ?, level = ?, domain = ? WHERE id = ?''',
                (profile_data.get('name'), profile_data.get('phone'), profile_data.get('level'), profile_data.get('domain'), user_id)
            )
        else:
            cursor.execute(
                '''INSERT INTO users (name, email, phone, level, domain) VALUES (?, ?, ?, ?, ?)''',
                (profile_data.get('name'), profile_data.get('email'), profile_data.get('phone'), profile_data.get('level'), profile_data.get('domain'))
            )
            user_id = cursor.lastrowid

        # Save history record
        cursor.execute('''
            INSERT INTO history (user_id, domain, skills, time, generated_output)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            user_id,
            profile_data.get('domain'),
            profile_data.get('skills'),
            profile_data.get('time'),
            generated_output
        ))

        conn.commit()
        return user_id

def get_history_by_email(email):
    with get_db_connection() as conn:
        cursor = conn.cursor()

        cursor.execute('''
            SELECT h.*, u.name 
            FROM history h
            JOIN users u ON h.user_id = u.id
            WHERE u.email = ?
            ORDER BY h.timestamp DESC
        ''', (email,))

        history = cursor.fetchall()
        return history

# additional helpers

def save_projects(user_email, projects_list, conn=None):
    """Insert projects into projects table and return list annotated with ids.
    
    Args:
        user_email: User's email address
        projects_list: List of project dictionaries to insert
        conn: Optional existing database connection. If None, creates a new one.
    
    Returns:
        List of projects with inserted database IDs
    """
    if conn is None:
        # Create new connection context
        with get_db_connection() as conn:
            return _save_projects_impl(user_email, projects_list, conn)
    else:
        # Reuse provided connection
        return _save_projects_impl(user_email, projects_list, conn)

def _save_projects_impl(user_email, projects_list, conn):
    """Internal implementation of save_projects."""
    cursor = conn.cursor()
    result = []
    for proj in projects_list:
        title = proj.get('title') or proj.get('project_title') or ''
        full = json.dumps(proj)
        # Extract domain and tags from project JSON
        domain = proj.get('domain') or 'General'
        tags = json.dumps(proj.get('tags', []))
        cursor.execute(
            '''INSERT INTO projects (user_email, project_title, full_json_output, domain, tags, views)
               VALUES (?, ?, ?, ?, ?, 0)''',
            (user_email, title, full, domain, tags)
        )
        proj_id = cursor.lastrowid
        new_proj = proj.copy()
        new_proj['id'] = proj_id
        result.append(new_proj)
        # Record a search interaction using the same connection
        _record_interaction_impl(user_email, proj_id, 'search', conn)
    
    conn.commit()
    return result

def get_total_projects(email):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as cnt FROM projects WHERE user_email = ?', (email,))
        cnt = cursor.fetchone()['cnt']
    return cnt

def get_kanban_count(email):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*) as cnt FROM tasks WHERE user_email = ? AND project_id IS NOT NULL', (email,))
        cnt = cursor.fetchone()['cnt']
    return cnt

def get_completed_tasks_count(email):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) as cnt FROM tasks WHERE user_email = ? AND status = 'done'", (email,))
        cnt = cursor.fetchone()['cnt']
    return cnt

def get_recent_searches(email, limit=5):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT h.domain, h.skills, h.time, h.timestamp
            FROM history h
            JOIN users u ON h.user_id = u.id
            WHERE u.email = ?
            ORDER BY h.timestamp DESC
            LIMIT ?
        ''', (email, limit))
        rows = cursor.fetchall()
    return rows

def get_user_by_email(email):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        user = cursor.fetchone()
    return user

def get_project_by_id(proj_id):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM projects WHERE id = ?', (proj_id,))
        proj = cursor.fetchone()
    return proj

def add_task(user_email, project_id=None, task_name=None):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if project_id:
            cursor.execute('SELECT project_title FROM projects WHERE id = ?', (project_id,))
            row = cursor.fetchone()
            if row and not task_name:
                task_name = row['project_title']
        task_name = task_name or ''
        cursor.execute('''
            INSERT INTO tasks (user_email, project_id, task_name, status)
            VALUES (?, ?, ?, 'todo')
        ''', (user_email, project_id, task_name))
        conn.commit()

def update_task_status(task_id, status):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        if status not in ('todo', 'progress', 'done'):
            return
        cursor.execute('UPDATE tasks SET status = ? WHERE id = ?', (status, task_id))
        conn.commit()

def get_tasks_by_user(email):
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM tasks WHERE user_email = ? ORDER BY created_at', (email,))
        rows = cursor.fetchall()
    return rows


# ===== RECOMMENDATION SYSTEM FUNCTIONS =====

def record_interaction(user_email, project_id, interaction_type, conn=None):
    """Record user interaction with a project.
    
    Args:
        user_email: User's email address
        project_id: ID of the project being interacted with
        interaction_type: Type of interaction ('search', 'click', or 'save')
        conn: Optional existing database connection. If None, creates a new one.
    """
    if conn is None:
        # Create new connection context
        with get_db_connection() as conn:
            _record_interaction_impl(user_email, project_id, interaction_type, conn)
            conn.commit()
    else:
        # Reuse provided connection (caller handles commit)
        _record_interaction_impl(user_email, project_id, interaction_type, conn)

def _record_interaction_impl(user_email, project_id, interaction_type, conn):
    """Internal implementation of record_interaction."""
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO project_interactions (user_email, project_id, interaction_type)
        VALUES (?, ?, ?)
    ''', (user_email, project_id, interaction_type))

    # Update user preference score
    score_map = {'search': 2, 'click': 1, 'save': 3}
    score = score_map.get(interaction_type, 0)

    # Get domain of the project
    cursor.execute('SELECT domain FROM projects WHERE id = ?', (project_id,))
    proj = cursor.fetchone()
    if proj:
        domain = proj['domain'] or 'General'
        # Pass the same connection to avoid nesting
        _update_user_preference_impl(user_email, domain, score, conn)


def update_user_preference(user_email, domain, score_increment, conn=None):
    """Update or insert user preference score for a domain.
    
    Args:
        user_email: User's email address
        domain: Project domain name
        score_increment: Points to add to the domain score
        conn: Optional existing database connection. If None, creates a new one.
    """
    if conn is None:
        # Create new connection context
        with get_db_connection() as conn:
            _update_user_preference_impl(user_email, domain, score_increment, conn)
            conn.commit()
    else:
        # Reuse provided connection
        _update_user_preference_impl(user_email, domain, score_increment, conn)

def _update_user_preference_impl(user_email, domain, score_increment, conn):
    """Internal implementation of update_user_preference."""
    cursor = conn.cursor()

    cursor.execute('SELECT score FROM user_preferences WHERE user_email = ? AND domain = ?',
                   (user_email, domain))
    existing = cursor.fetchone()

    if existing:
        new_score = existing['score'] + score_increment
        cursor.execute('''
            UPDATE user_preferences SET score = ?, last_updated = CURRENT_TIMESTAMP
            WHERE user_email = ? AND domain = ?
        ''', (new_score, user_email, domain))
    else:
        cursor.execute('''
            INSERT INTO user_preferences (user_email, domain, score, last_updated)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (user_email, domain, score_increment))


def get_user_top_domains(user_email, limit=3):
    """Get top N domains user is interested in."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT domain, score FROM user_preferences
            WHERE user_email = ?
            ORDER BY score DESC
            LIMIT ?
        ''', (user_email, limit))
        results = cursor.fetchall()
    return results


def get_user_recent_project(user_email):
    """Get user's most recent project/search."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT p.* FROM projects p
            WHERE p.user_email = ?
            ORDER BY p.created_at DESC
            LIMIT 1
        ''', (user_email,))
        result = cursor.fetchone()
    return result


def get_projects_by_domain_and_tags(domain, tags_json, limit=10):
    """Get projects matching domain and tags, excluding user's own projects."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Parse tags list
        try:
            user_tags = json.loads(tags_json) if isinstance(tags_json, str) else tags_json
        except:
            user_tags = []
        
        # Get projects matching domain
        cursor.execute('''
            SELECT * FROM projects
            WHERE domain = ? 
            ORDER BY views DESC
            LIMIT ?
        ''', (domain, limit))
        
        results = cursor.fetchall()
    return results


def get_trending_projects(limit=5):
    """Get trending projects based on engagement."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Calculate trending score: views*0.5 + saved*0.3 + clicks*0.2
        cursor.execute('''
            SELECT p.id, p.user_email, p.project_title, p.domain, p.tags,
                   p.views,
                   COALESCE(COUNT(CASE WHEN i.interaction_type = 'save' THEN 1 END), 0) as save_count,
                   COALESCE(COUNT(CASE WHEN i.interaction_type = 'click' THEN 1 END), 0) as click_count,
                   (p.views * 0.5 + COALESCE(COUNT(CASE WHEN i.interaction_type = 'save' THEN 1 END), 0) * 0.3
                    + COALESCE(COUNT(CASE WHEN i.interaction_type = 'click' THEN 1 END), 0) * 0.2) as trending_score
            FROM projects p
            LEFT JOIN project_interactions i ON p.id = i.project_id
            GROUP BY p.id
            ORDER BY trending_score DESC
            LIMIT ?
        ''', (limit,))
        
        results = cursor.fetchall()
    return results


def increment_project_views(project_id):
    """Increment view count for a project."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE projects SET views = views + 1 WHERE id = ?
        ''', (project_id,))
        conn.commit()


def get_all_projects_paginated(limit=20, offset=0):
    """Get all public projects with pagination."""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM projects
            ORDER BY created_at DESC
            LIMIT ? OFFSET ?
        ''', (limit, offset))
        results = cursor.fetchall()
    return results


def recover_database():
    """Attempt to recover from database lock issues."""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            # Check if there's an active transaction before rolling back
            cursor.execute("SELECT * FROM sqlite_master WHERE type='table' LIMIT 1")
            # Only rollback if we can determine there's potentially an active transaction
            # For safety, we'll skip the rollback and just vacuum
            cursor.execute('VACUUM')
            conn.commit()
        return True
    except Exception as e:
        print("Database recovery failed:", e)
        return False


def update_project_full_json(project_id, full_json_output, conn=None):
    """Update the full_json_output field for a specific project.
    
    Args:
        project_id: The ID of the project to update
        full_json_output: The JSON string to store
        conn: Optional existing database connection. If None, creates a new one.
    
    Returns:
        True if update was successful, False otherwise
    """
    if conn is None:
        # Create new connection context
        with get_db_connection() as conn:
            return _update_project_full_json_impl(project_id, full_json_output, conn)
    else:
        # Reuse provided connection
        return _update_project_full_json_impl(project_id, full_json_output, conn)


def _update_project_full_json_impl(project_id, full_json_output, conn):
    """Internal implementation of update_project_full_json."""
    try:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE projects SET full_json_output = ? WHERE id = ?
        ''', (full_json_output, project_id))
        conn.commit()
        return cursor.rowcount > 0  # Returns True if at least one row was updated
    except Exception as e:
        print(f"Error updating project full_json_output: {e}")
        return False

=======
from datetime import datetime
from config import Config

def get_db_connection():
    conn = sqlite3.connect(Config.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL
        )
    ''')
    
    # Create history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            domain TEXT,
            skills TEXT,
            time TEXT,
            generated_output TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def save_result(name, email, domain, skills, time, generated_output):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Check if user exists
    cursor.execute('SELECT id FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    
    if user:
        user_id = user['id']
        # Update name if changed (optional, but good practice)
        cursor.execute('UPDATE users SET name = ? WHERE id = ?', (name, user_id))
    else:
        cursor.execute('INSERT INTO users (name, email) VALUES (?, ?)', (name, email))
        user_id = cursor.lastrowid
        
    # Save history
    cursor.execute('''
        INSERT INTO history (user_id, domain, skills, time, generated_output)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, domain, skills, time, generated_output))
    
    conn.commit()
    conn.close()

def get_history_by_email(email):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT h.*, u.name 
        FROM history h
        JOIN users u ON h.user_id = u.id
        WHERE u.email = ?
        ORDER BY h.timestamp DESC
    ''', (email,))
    
    history = cursor.fetchall()
    conn.close()
    return history
>>>>>>> 123954ae025f9cc16633fe3d4b756db2bc86266e
