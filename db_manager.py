"""
db_manager.py
Refactored database module with full admin panel support for Zig-Zag.
Includes: schema migration, connection context manager, add/update/delete/restore,
pagination, search, bulk actions, activity logging, and data validation.
"""

import sqlite3
import logging
import json
from contextlib import contextmanager
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple, Union

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

DB_NAME = 'all_in_one_cars.db'

# ----------------------------------------------------------------------
# 1. Database schema (full, consistent)
# ----------------------------------------------------------------------
SCHEMA_VERSION = 2

TABLES = {
    "cars": """
        token TEXT PRIMARY KEY,
        brand TEXT NOT NULL,
        model TEXT NOT NULL,
        price REAL CHECK(price >= 0),
        location TEXT,
        mileage TEXT,
        mfg_year TEXT,
        reg_year TEXT,
        engine_cc TEXT,
        color TEXT,
        salutation TEXT,
        comm_percent TEXT,
        loan_amount REAL,
        commission_amt REAL,
        spare_url TEXT,
        is_bidding INTEGER DEFAULT 0,
        bidding_start_time TEXT,
        seller_notes TEXT,
        image TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Deleted')),
        upload_date TEXT DEFAULT CURRENT_TIMESTAMP,
        post_date TEXT DEFAULT CURRENT_TIMESTAMP
    """,
    "motorcycles": """
        token TEXT PRIMARY KEY,
        make TEXT NOT NULL,
        model TEXT NOT NULL,
        price REAL CHECK(price >= 0),
        location TEXT,
        mileage TEXT,
        year TEXT,
        image TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Deleted')),
        upload_date TEXT DEFAULT CURRENT_TIMESTAMP
    """,
    "general_items": """
        token TEXT PRIMARY KEY,
        item_name TEXT NOT NULL,
        category TEXT,
        price REAL CHECK(price >= 0),
        location TEXT,
        image TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Deleted')),
        upload_date TEXT DEFAULT CURRENT_TIMESTAMP
    """,
    "jobs": """
        token TEXT PRIMARY KEY,
        company_name TEXT NOT NULL,
        position TEXT NOT NULL,
        salary TEXT,
        location TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Deleted')),
        upload_date TEXT DEFAULT CURRENT_TIMESTAMP
    """,
    "name_cards": """
        token TEXT PRIMARY KEY,
        name TEXT NOT NULL,
        profession TEXT,
        phone TEXT,
        location TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Deleted')),
        upload_date TEXT DEFAULT CURRENT_TIMESTAMP
    """,
    "admin_activity_log": """
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        admin_user TEXT,
        action TEXT,
        category TEXT,
        token TEXT,
        details TEXT,
        timestamp TEXT DEFAULT CURRENT_TIMESTAMP
    """
}

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_cars_status ON cars(status);",
    "CREATE INDEX IF NOT EXISTS idx_cars_upload ON cars(upload_date);",
    "CREATE INDEX IF NOT EXISTS idx_motorcycles_status ON motorcycles(status);",
    "CREATE INDEX IF NOT EXISTS idx_general_status ON general_items(status);",
    "CREATE INDEX IF NOT EXISTS idx_jobs_status ON jobs(status);",
    "CREATE INDEX IF NOT EXISTS idx_namecards_status ON name_cards(status);",
    "CREATE INDEX IF NOT EXISTS idx_log_timestamp ON admin_activity_log(timestamp);",
]

# ----------------------------------------------------------------------
# 2. Connection management
# ----------------------------------------------------------------------
@contextmanager
def get_connection():
    """Context manager for database connection. Auto-commits and closes."""
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # enable dict-like access
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Database error: {e}")
        raise
    finally:
        conn.close()

def setup_database():
    """Create all tables if not exist and apply schema migrations."""
    with get_connection() as conn:
        cursor = conn.cursor()
        # Create tables
        for table_name, schema in TABLES.items():
            # 🌟 MASTER FIX: Added brackets () around {schema} to fix syntax error
            cursor.execute(f"CREATE TABLE IF NOT EXISTS {table_name} ({schema})")
        # Create indexes
        for idx_sql in INDEXES:
            cursor.execute(idx_sql)
        # Store schema version
        cursor.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER)")
        cursor.execute("SELECT version FROM schema_version")
        row = cursor.fetchone()
        if not row:
            cursor.execute("INSERT INTO schema_version (version) VALUES (?)", (SCHEMA_VERSION,))
        elif row[0] < SCHEMA_VERSION:
            logger.info(f"Upgrading schema from v{row[0]} to v{SCHEMA_VERSION}")
            # future migration logic can go here
            cursor.execute("UPDATE schema_version SET version = ?", (SCHEMA_VERSION,))
    logger.info("Database setup complete.")

# ----------------------------------------------------------------------
# 3. Helper: get table name from category
# ----------------------------------------------------------------------
CATEGORY_TABLE_MAP = {
    "Car": "cars",
    "Motorcycle": "motorcycles",
    "General Item": "general_items",
    "Job": "jobs",
    "Name Card": "name_cards"
}

def get_table_name(category: str) -> Optional[str]:
    return CATEGORY_TABLE_MAP.get(category)

def get_category_from_table(table: str) -> Optional[str]:
    for cat, tbl in CATEGORY_TABLE_MAP.items():
        if tbl == table:
            return cat
    return None

# ----------------------------------------------------------------------
# 4. Add / Update listings (with validation)
# ----------------------------------------------------------------------
def validate_listing_data(category: str, data: Dict[str, Any]) -> Tuple[bool, Optional[str]]:
    """Basic validation. Returns (is_valid, error_message)."""
    required_fields = {
        "Car": ["brand", "model"],
        "Motorcycle": ["make", "model"],
        "General Item": ["item_name"],
        "Job": ["company_name", "position"],
        "Name Card": ["name"]
    }
    req = required_fields.get(category, [])
    for field in req:
        if not data.get(field):
            return False, f"Missing required field: {field}"
    if "price" in data and data["price"] is not None:
        try:
            price = float(data["price"])
            if price < 0:
                return False, "Price cannot be negative"
        except (ValueError, TypeError):
            return False, "Price must be a number"
    return True, None

def add_listing(category: str, data: Dict[str, Any], admin_user: str = "admin") -> Optional[str]:
    """
    Insert a new listing.
    Returns token if successful, else None.
    """
    table = get_table_name(category)
    if not table:
        logger.error(f"Invalid category: {category}")
        return None
    
    valid, err = validate_listing_data(category, data)
    if not valid:
        logger.error(f"Validation failed: {err}")
        return None
    
    # Generate token if not provided
    token = data.get("token")
    if not token:
        import uuid
        token = str(uuid.uuid4())[:8]
    
    # Prepare columns and placeholders
    columns = list(data.keys())
    # Ensure token is included
    if "token" not in columns:
        columns.append("token")
        data["token"] = token
    # Ensure upload_date is set if not provided
    if "upload_date" not in columns or not data.get("upload_date"):
        data["upload_date"] = datetime.now().isoformat()
        columns.append("upload_date")
    
    placeholders = ",".join(["?"] * len(columns))
    col_names = ",".join(columns)
    values = [data.get(col) for col in columns]
    
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"INSERT INTO {table} ({col_names}) VALUES ({placeholders})", values)
            # Log activity
            log_activity(admin_user, "ADD", category, token, json.dumps(data))
        logger.info(f"Added {category} with token {token}")
        return token
    except sqlite3.IntegrityError as e:
        logger.error(f"Duplicate token or constraint error: {e}")
        return None
    except Exception as e:
        logger.error(f"Add failed: {e}")
        return None

def update_listing(category: str, token: str, data: Dict[str, Any], admin_user: str = "admin") -> bool:
    """
    Update an existing listing.
    Returns True on success.
    """
    table = get_table_name(category)
    if not table:
        return False
    
    # Remove token from data if present (cannot change primary key)
    data.pop("token", None)
    
    if not data:
        return True  # nothing to update
    
    set_clause = ", ".join([f"{k} = ?" for k in data.keys()])
    values = list(data.values()) + [token]
    
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(f"UPDATE {table} SET {set_clause} WHERE token = ?", values)
            if cursor.rowcount == 0:
                logger.warning(f"No {category} found with token {token}")
                return False
            log_activity(admin_user, "UPDATE", category, token, json.dumps(data))
        logger.info(f"Updated {category} {token}")
        return True
    except Exception as e:
        logger.error(f"Update failed: {e}")
        return False

# ----------------------------------------------------------------------
# 5. Soft delete / restore / hard delete
# ----------------------------------------------------------------------
def soft_delete_item(token: str, category: str, admin_user: str = "admin") -> bool:
    table = get_table_name(category)
    if not table:
        return False
    try:
        with get_connection() as conn:
            conn.execute(f"UPDATE {table} SET status = 'Deleted' WHERE token = ?", (token,))
            log_activity(admin_user, "SOFT_DELETE", category, token, "")
        return True
    except Exception as e:
        logger.error(f"Soft delete error: {e}")
        return False

def restore_item(token: str, category: str, admin_user: str = "admin") -> bool:
    table = get_table_name(category)
    if not table:
        return False
    try:
        with get_connection() as conn:
            conn.execute(f"UPDATE {table} SET status = 'Active' WHERE token = ?", (token,))
            log_activity(admin_user, "RESTORE", category, token, "")
        return True
    except Exception as e:
        logger.error(f"Restore error: {e}")
        return False

def hard_delete_item(token: str, category: str, admin_user: str = "admin") -> bool:
    """Permanently delete from database. Use with caution."""
    table = get_table_name(category)
    if not table:
        return False
    try:
        with get_connection() as conn:
            conn.execute(f"DELETE FROM {table} WHERE token = ?", (token,))
            log_activity(admin_user, "HARD_DELETE", category, token, "")
        return True
    except Exception as e:
        logger.error(f"Hard delete error: {e}")
        return False

# ----------------------------------------------------------------------
# 6. Bulk actions
# ----------------------------------------------------------------------
def bulk_soft_delete(tokens: List[Tuple[str, str]], admin_user: str = "admin") -> Dict[str, int]:
    """
    tokens: list of (token, category)
    Returns dict with success_count, failure_count
    """
    success = 0
    failure = 0
    for token, cat in tokens:
        if soft_delete_item(token, cat, admin_user):
            success += 1
        else:
            failure += 1
    return {"success": success, "failure": failure}

def bulk_restore(tokens: List[Tuple[str, str]], admin_user: str = "admin") -> Dict[str, int]:
    success = 0
    failure = 0
    for token, cat in tokens:
        if restore_item(token, cat, admin_user):
            success += 1
        else:
            failure += 1
    return {"success": success, "failure": failure}

# ----------------------------------------------------------------------
# 7. Admin dashboard stats
# ----------------------------------------------------------------------
def get_admin_dashboard_stats() -> Dict[str, int]:
    stats = {"cars": 0, "bikes": 0, "items": 0, "cards": 0, "jobs": 0}
    with get_connection() as conn:
        cursor = conn.cursor()
        # Cars
        cursor.execute("SELECT COUNT(*) FROM cars WHERE status != 'Deleted'")
        stats["cars"] = cursor.fetchone()[0]
        # Motorcycles
        cursor.execute("SELECT COUNT(*) FROM motorcycles WHERE status != 'Deleted'")
        stats["bikes"] = cursor.fetchone()[0]
        # General items
        cursor.execute("SELECT COUNT(*) FROM general_items WHERE status != 'Deleted'")
        stats["items"] = cursor.fetchone()[0]
        # Name cards
        cursor.execute("SELECT COUNT(*) FROM name_cards WHERE status != 'Deleted'")
        stats["cards"] = cursor.fetchone()[0]
        # Jobs
        cursor.execute("SELECT COUNT(*) FROM jobs WHERE status != 'Deleted'")
        stats["jobs"] = cursor.fetchone()[0]
    return stats

# ----------------------------------------------------------------------
# 8. Listings with pagination, search, filter
# ----------------------------------------------------------------------
def get_all_admin_listings(
    limit: int = 50,
    offset: int = 0,
    search_text: str = "",
    category_filter: str = "",
    is_trash: bool = False,
    sort_by: str = "date_desc"
) -> List[Dict[str, Any]]:
    """
    Returns list of listings as dicts.
    sort_by: 'date_desc', 'date_asc', 'title_asc', 'title_desc'
    """
    all_rows = []
    status_condition = "status = 'Deleted'" if is_trash else "status != 'Deleted'"
    search_lower = f"%{search_text.lower()}%" if search_text else None
    
    # Define queries for each table (with optional search)
    queries = []
    if not category_filter or category_filter == "Car":
        sql = f"SELECT token, 'Car' as category, brand || ' ' || model as title, status, upload_date FROM cars WHERE {status_condition}"
        if search_text:
            sql += " AND (LOWER(brand) LIKE ? OR LOWER(model) LIKE ?)"
            queries.append((sql, (search_lower, search_lower)))
        else:
            queries.append((sql, ()))
    if not category_filter or category_filter == "Motorcycle":
        sql = f"SELECT token, 'Motorcycle' as category, make || ' ' || model as title, status, upload_date FROM motorcycles WHERE {status_condition}"
        if search_text:
            sql += " AND (LOWER(make) LIKE ? OR LOWER(model) LIKE ?)"
            queries.append((sql, (search_lower, search_lower)))
        else:
            queries.append((sql, ()))
    if not category_filter or category_filter == "General Item":
        sql = f"SELECT token, 'General Item' as category, item_name as title, status, upload_date FROM general_items WHERE {status_condition}"
        if search_text:
            sql += " AND LOWER(item_name) LIKE ?"
            queries.append((sql, (search_lower,)))
        else:
            queries.append((sql, ()))
    if not category_filter or category_filter == "Job":
        sql = f"SELECT token, 'Job' as category, company_name || ' - ' || position as title, status, upload_date FROM jobs WHERE {status_condition}"
        if search_text:
            sql += " AND (LOWER(company_name) LIKE ? OR LOWER(position) LIKE ?)"
            queries.append((sql, (search_lower, search_lower)))
        else:
            queries.append((sql, ()))
    if not category_filter or category_filter == "Name Card":
        sql = f"SELECT token, 'Name Card' as category, name || ' - ' || profession as title, status, upload_date FROM name_cards WHERE {status_condition}"
        if search_text:
            sql += " AND LOWER(name) LIKE ?"
            queries.append((sql, (search_lower,)))
        else:
            queries.append((sql, ()))
    
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        for sql, params in queries:
            cursor.execute(sql, params)
            for row in cursor.fetchall():
                all_rows.append(dict(row))
    
    # Sort
    reverse = True
    if sort_by == "date_asc":
        reverse = False
    elif sort_by == "title_asc":
        all_rows.sort(key=lambda x: x["title"].lower())
        reverse = False
    elif sort_by == "title_desc":
        all_rows.sort(key=lambda x: x["title"].lower())
        reverse = True
    else:  # date_desc default
        all_rows.sort(key=lambda x: x["upload_date"] or "", reverse=True)
    
    if sort_by in ("date_desc", "date_asc"):
        all_rows.sort(key=lambda x: x["upload_date"] or "", reverse=reverse)
    
    # Paginate
    return all_rows[offset:offset+limit]

def get_listing_details(category: str, token: str) -> Optional[Dict[str, Any]]:
    """Fetch full details of a single listing."""
    table = get_table_name(category)
    if not table:
        return None
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(f"SELECT * FROM {table} WHERE token = ?", (token,))
        row = cursor.fetchone()
        return dict(row) if row else None

# ----------------------------------------------------------------------
# 9. Activity logging
# ----------------------------------------------------------------------
def log_activity(admin_user: str, action: str, category: str, token: str, details: str):
    """Insert an entry into admin_activity_log."""
    try:
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO admin_activity_log (admin_user, action, category, token, details, timestamp) VALUES (?, ?, ?, ?, ?, ?)",
                (admin_user, action, category, token, details, datetime.now().isoformat())
            )
    except Exception as e:
        logger.error(f"Failed to log activity: {e}")

def get_activity_log(limit: int = 100) -> List[Dict[str, Any]]:
    with get_connection() as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM admin_activity_log ORDER BY timestamp DESC LIMIT ?", (limit,)
        )
        return [dict(row) for row in cursor.fetchall()]

# ----------------------------------------------------------------------
# 10. Export data (simple JSON)
# ----------------------------------------------------------------------
def export_all_listings() -> Dict[str, List[Dict]]:
    """Export all non-deleted listings as a dict of lists."""
    result = {}
    for cat, table in CATEGORY_TABLE_MAP.items():
        with get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {table} WHERE status != 'Deleted'")
            result[cat] = [dict(row) for row in cursor.fetchall()]
    return result

# ----------------------------------------------------------------------
# Quick test (if run directly)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    setup_database()