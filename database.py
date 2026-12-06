
import sqlite3
import os
from werkzeug.security import generate_password_hash

def enforce_feedback_constraints(conn):
    duplicates = conn.execute("""
        SELECT token_id, COUNT(*) AS total
        FROM feedback
        GROUP BY token_id
        HAVING COUNT(*) > 1
    """).fetchall()

    if duplicates:
        duplicate_tokens = [row["token_id"] for row in duplicates]
        raise ValueError(
            "Cannot enforce one feedback per token; duplicate feedback exists "
            f"for token IDs: {duplicate_tokens}"
        )

    invalid_ratings = conn.execute("""
        SELECT feedback_id, rating
        FROM feedback
        WHERE rating < 1 OR rating > 5 OR rating IS NULL
    """).fetchall()

    if invalid_ratings:
        invalid_ids = [row["feedback_id"] for row in invalid_ratings]
        raise ValueError(
            "Cannot enforce ratings from 1 to 5; invalid feedback rows exist "
            f"with feedback IDs: {invalid_ids}"
        )

    conn.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS idx_feedback_unique_token
        ON feedback(token_id)
    """)

    conn.execute("""
        CREATE TRIGGER IF NOT EXISTS validate_feedback_rating_insert
        BEFORE INSERT ON feedback
        WHEN NEW.rating < 1 OR NEW.rating > 5 OR NEW.rating IS NULL
        BEGIN
            SELECT RAISE(ABORT, 'rating must be between 1 and 5');
        END
    """)

    conn.execute("""
        CREATE TRIGGER IF NOT EXISTS validate_feedback_rating_update
        BEFORE UPDATE OF rating ON feedback
        WHEN NEW.rating < 1 OR NEW.rating > 5 OR NEW.rating IS NULL
        BEGIN
            SELECT RAISE(ABORT, 'rating must be between 1 and 5');
        END
    """)


def get_db_connection(db_path=None):

    if db_path is None:
        db_path = os.environ.get(
            "SMARTQ_DB_PATH",
            "smartq.db"
        )

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


def create_tables():
    conn = get_db_connection()

    try:
        conn.execute("BEGIN IMMEDIATE")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT DEFAULT 'customer'
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tokens (
                token_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                status TEXT DEFAULT 'WAITING',
                readiness TEXT DEFAULT 'READY',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                counter INTEGER,
                priority INTEGER NOT NULL DEFAULT 5,
                joined_at INTEGER,
                ready_at INTEGER,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        columns = {
            column["name"]
            for column in conn.execute(
                "PRAGMA table_info(tokens)"
            ).fetchall()
        }

        migrations = {
            "readiness": (
                "ALTER TABLE tokens "
                "ADD COLUMN readiness TEXT DEFAULT 'READY'"
            ),
            "counter": (
                "ALTER TABLE tokens ADD COLUMN counter INTEGER"
            ),
            "priority": (
                "ALTER TABLE tokens "
                "ADD COLUMN priority INTEGER NOT NULL DEFAULT 5"
            ),
            "joined_at": (
                "ALTER TABLE tokens ADD COLUMN joined_at INTEGER"
            ),
            "ready_at": (
                "ALTER TABLE tokens ADD COLUMN ready_at INTEGER"
            ),
        }

        for column_name, sql in migrations.items():
            if column_name not in columns:
                conn.execute(sql)

        conn.execute("""
            UPDATE tokens
            SET priority = 5
            WHERE priority IS NULL
        """)

        conn.execute("""
            UPDATE tokens
            SET joined_at = unixepoch(created_at)
            WHERE joined_at IS NULL
        """)

        conn.execute("""
            UPDATE tokens
            SET ready_at = unixepoch(created_at)
            WHERE ready_at IS NULL
        """)

        invalid_tokens = conn.execute("""
            SELECT token_id
            FROM tokens
            WHERE priority IS NULL
               OR priority < 1
               OR priority > 10
               OR joined_at IS NULL
               OR joined_at <= 0
               OR ready_at IS NULL
               OR ready_at <= 0
        """).fetchall()

        if invalid_tokens:
            invalid_ids = [row["token_id"] for row in invalid_tokens]
            raise ValueError(
                "Token schema validation failed. Invalid token IDs: "
                f"{invalid_ids}"
            )

        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,
                token_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                rating INTEGER NOT NULL,
                comment TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (token_id) REFERENCES tokens(token_id),
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        conn.execute("""
    CREATE TABLE IF NOT EXISTS product_requests (
        request_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        product_name TEXT NOT NULL,
        description TEXT,
        status TEXT NOT NULL DEFAULT 'PENDING',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    )
""")

        enforce_feedback_constraints(conn)

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def create_initial_staff():
    email = os.environ.get("SMARTQ_STAFF_EMAIL", "").strip().lower()
    password = os.environ.get("SMARTQ_STAFF_PASSWORD", "")
    name = os.environ.get("SMARTQ_STAFF_NAME", "SmartQ Staff").strip()

    if not email or not password:
        return

    if len(password) < 12:
        raise ValueError("Staff password must be at least 12 characters.")

    conn = get_db_connection()

    try:
        existing = conn.execute(
            "SELECT role FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if existing:
            if existing["role"] != "staff":
                raise ValueError(
                    "The configured staff email already belongs "
                    "to a non-staff account."
                )
            return

        conn.execute("""
            INSERT INTO users (name, email, password_hash, role)
            VALUES (?, ?, ?, 'staff')
        """, (
            name,
            email,
            generate_password_hash(password)
        ))

        conn.commit()

    finally:
        conn.close()
if __name__ == "__main__":
    create_tables()
    print("SmartQ database created successfully!")
