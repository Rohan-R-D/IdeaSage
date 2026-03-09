import os
import sys

# ensure workspace root is on import path
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

from database import db


def test_pragmas_on_new_connection():
    """Verify that the connection context manager sets expected PRAGMA values."""
    with db.get_db_connection() as conn:
        cur = conn.cursor()

        cur.execute("PRAGMA journal_mode")
        mode = cur.fetchone()[0]
        assert mode.lower() == "wal"

        cur.execute("PRAGMA synchronous")
        sync = cur.fetchone()[0]
        # expecting NORMAL (1) or FULL (2); NORMAL is our default
        assert sync >= 1

        cur.execute("PRAGMA foreign_keys")
        fk = cur.fetchone()[0]
        assert fk == 1
