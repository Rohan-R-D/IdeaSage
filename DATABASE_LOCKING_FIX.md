# SQLite Database Locking Issue - Resolution

## Problem Description

The SmartSage application was experiencing **"database is locked" errors** during project generation because of **nested database connections**. A single transaction would open multiple database connections sequentially, causing SQLite to lock.

### Call Chain (Before Fix)
```
/generate POST request
    ↓
AI generates projects (no DB access)
    ↓
save_result() - opens connection #1
    ↓
save_projects() - opens connection #2
    ↓
[Loop] for each project:
    record_interaction() - opens connection #3
        ↓
        _update_user_preference_impl()
```

This creates a situation where:
1. Multiple connections are attempting to write sequentially
2. SQLite's default locking mechanism causes contention
3. Concurrent requests can easily hit lock timeouts

---

## Solution: Connection Reuse Pattern

The fix implements a **connection reuse pattern** where function parameters accept an optional database connection:

### Pattern Definition

```python
def function_name(arg1, arg2, conn=None):
    """Function that can accept an optional connection.
    
    Args:
        conn: Optional database connection. If None, creates a new one.
    """
    if conn is None:
        # Standalone mode: create connection
        with get_db_connection() as conn:
            return _impl(arg1, arg2, conn)
    else:
        # Reuse mode: use provided connection
        return _impl(arg1, arg2, conn)

def _impl(arg1, arg2, conn):
    """Internal implementation using the provided connection."""
    cursor = conn.cursor()
    # ... database operations ...
    # Note: DO NOT commit here
```

---

## Changes Made

### 1. Modified Functions for Connection Reuse

#### `save_projects(user_email, projects_list, conn=None)`
- **Before**: Opened a connection, inserted projects, called `record_interaction()` (which opened another connection)
- **After**: Accepts optional `conn` parameter. Passes it to `_record_interaction_impl()` to reuse
- **Commits**: Only commits if no connection was provided

#### `record_interaction(user_email, project_id, interaction_type, conn=None)`
- **Before**: Opened a new connection, called `update_user_preference()` (which opened another connection)
- **After**: Accepts optional `conn` parameter. Passes it to `_update_user_preference_impl()` to reuse
- **Commits**: Only commits if no connection was provided

#### `update_user_preference(user_email, domain, score_increment, conn=None)`
- **Before**: Always opened its own connection
- **After**: Accepts optional `conn` parameter
- **Commits**: Only commits if no connection was provided

### 2. Internal Implementation Functions

Created internal `_impl` versions for each function:
- `_save_projects_impl(user_email, projects_list, conn)`
- `_record_interaction_impl(user_email, project_id, interaction_type, conn)`
- `_update_user_preference_impl(user_email, domain, score_increment, conn)`

These internal functions:
- Always receive a valid connection object
- Perform database operations without creating new connections
- **NEVER commit** (caller is responsible for commits)
- Handle one specific responsibility

### 3. Enhanced Database Connection Context Manager

Updated `get_db_connection()` to apply performance and safety PRAGMAs:

```python
@contextmanager
def get_db_connection():
    conn = sqlite3.connect(Config.DB_PATH, timeout=30.0, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    
    # Apply pragmas for better concurrency and performance
    conn.execute("PRAGMA journal_mode=WAL;")          # Write-Ahead Logging
    conn.execute("PRAGMA synchronous=NORMAL;")        # Balance speed/safety
    conn.execute("PRAGMA foreign_keys=ON;")           # Enforce constraints
    conn.execute("PRAGMA temp_store=MEMORY;")         # Keep temp tables in RAM
    conn.execute("PRAGMA cache_size=-8000;")          # Limit memory usage
    
    yield conn
```

### 4. Added busy_timeout PRAGMA in init_db()

```python
def init_db():
    with get_db_connection() as conn:
        cursor = conn.cursor()
        # Set a timeout to handle concurrent write contention gracefully
        conn.execute("PRAGMA busy_timeout=5000;")
        # ... rest of initialization ...
```

This tells SQLite to wait up to 5 seconds if the database is locked, instead of failing immediately.

---

## Call Chain (After Fix)

```
/generate POST request
    ↓
AI generates projects (no DB access)
    ↓
save_result() - opens connection #1
    ↓
save_projects(email, projects)
    ↓
with get_db_connection() as conn:
    for each project:
        _save_projects_impl(email, projects, conn)
            ↓
            for each proj:
                _record_interaction_impl(email, proj_id, 'search', conn)
                    ↓
                    _update_user_preference_impl(email, domain, score, conn)
    
    conn.commit()  <-- Single commit for entire operation
```

### Key Benefits

✅ **Single Connection**: All operations within `save_projects()` use ONE connection  
✅ **Single Commit**: All writes committed atomically in one transaction  
✅ **No Nesting**: No connections are created while another is in use  
✅ **Atomic Operations**: Entire project batch succeeds or fails together  
✅ **Timeout Safety**: 5-second `busy_timeout` handles transient contention  
✅ **WAL Mode**: Write-Ahead Logging allows concurrent reads during writes  

---

## Database Configuration (PRAGMAs)

| PRAGMA | Value | Purpose |
|--------|-------|---------|
| journal_mode | WAL | Write-Ahead Logging enables concurrent readers |
| synchronous | NORMAL | Balanced safety/performance (no full fsync) |
| foreign_keys | ON | Enforce referential integrity |
| temp_store | MEMORY | Keep temporary tables in RAM for speed |
| cache_size | -8000 | Limit page cache to 8 MB |
| busy_timeout | 5000 | Wait 5 seconds before lock timeout |

---

## Testing

All 11 unit tests pass:
```
tests/test_db_connection.py::test_pragmas_on_new_connection  ✓
tests/test_recommendation_service.py  (7 tests)              ✓
tests/test_routes.py  (3 tests)                              ✓
```

### Test Coverage
- ✅ Connection context manager applies PRAGMA settings correctly
- ✅ Optional connection parameter works (reuse mode)
- ✅ Standalone mode works (no connection provided)
- ✅ Route handlers work without database locking errors
- ✅ Recommendation logic integrates properly

---

## Usage in Routes

### Before (Problematic)
```python
response = generate_projects(profile_data)
# Error handling...
user_id = save_result(profile_data, json.dumps(project_data))  # Connection #1
projects = save_projects(email, [project_data])  # Connection #2 → nested #3
```

### After (Safe)
```python
response = generate_projects(profile_data)
# Error handling...
user_id = save_result(profile_data, json.dumps(project_data))  # Connection #1
projects = save_projects(email, [project_data])  # Connection #2, reuses for interactions
```

No code changes needed in route handlers—the new signature is backward-compatible!

---

## Future Improvements (Optional)

1. **Connection Pooling**: Use `sqlalchemy` or `pooling` for connection management
2. **Read-Write Separation**: Separate read-only and write operations more explicitly
3. **Bulk Operations**: Batch multiple inserts for better performance
4. **Connection Stats**: Log connection lifecycle for monitoring
5. **Circuit Breaker**: Gracefully handle repeated lock failures

---

## References

- [SQLite PRAGMA Documentation](https://www.sqlite.org/pragma.html)
- [SQLite Concurrency Best Practices](https://www.sqlite.org/wal.html)
- [Python sqlite3 Context Managers](https://docs.python.org/3/library/sqlite3.html#context-managers)
- SmartSage Issue Report: Database is locked during project generation

---

**Status**: ✅ Resolved and tested  
**Date**: March 6, 2026  
**Version**: 1.0
