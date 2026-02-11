import sqlite3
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
