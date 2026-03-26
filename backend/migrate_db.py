import sqlite3
import os

def migrate():
    db_path = "smartsage.db"
    
    if not os.path.exists(db_path):
        print("Database not found. Nothing to migrate.")
        return

    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    columns_to_add = [
        ("priority", "VARCHAR(50) DEFAULT 'medium'"),
        ("due_date", "DATETIME"),
        ("progress", "INTEGER DEFAULT 0"),
        ("notes", "TEXT")
    ]

    for col_name, col_type in columns_to_add:
        try:
            c.execute(f"ALTER TABLE tasks ADD COLUMN {col_name} {col_type}")
            print(f"Successfully added column: {col_name}")
        except sqlite3.OperationalError as e:
            print(f"Skipped {col_name} (likely already exists): {e}")

    conn.commit()
    conn.close()
    print("Migration complete.")

if __name__ == "__main__":
    migrate()
