
import argparse
import sqlite3
import sys
from pathlib import Path


EXPECTED_RECORDS = 29

ORIGINAL_COLUMNS = [
    "token_id",
    "user_id",
    "status",
    "created_at",
    "readiness",
    "counter",
]


def get_columns(conn):
    rows = conn.execute("PRAGMA table_info(tokens)").fetchall()
    return {row[1]: row for row in rows}


def migrate_database(db_path):
    path = Path(db_path).resolve()

    # Refuse to create a new database accidentally.
    if not path.is_file():
        raise FileNotFoundError(
            f"Database file does not exist: {path}"
        )

    # Open an existing database in read/write mode only.
    db_uri = path.as_uri() + "?mode=rw"

    conn = None

    try:
        conn = sqlite3.connect(
            db_uri,
            uri=True,
            isolation_level=None,
            timeout=10
        )

        conn.execute("PRAGMA foreign_keys = ON")

        # Check SQLite support for unixepoch().
        try:
            test_value = conn.execute(
                "SELECT unixepoch('2026-11-19 13:08:33')"
            ).fetchone()[0]
        except sqlite3.Error as exc:
            raise RuntimeError(
                "This SQLite version does not support unixepoch(). "
                "SQLite 3.38.0 or later is required."
            ) from exc

        if test_value is None:
            raise RuntimeError(
                "SQLite could not convert the test timestamp."
            )

        print("SQLite version:", sqlite3.sqlite_version)
        print("Database:", path)

        # Start one explicit transaction.
        conn.execute("BEGIN IMMEDIATE")

        columns = get_columns(conn)

        if not columns:
            raise RuntimeError("The tokens table does not exist.")

        for name in ORIGINAL_COLUMNS:
            if name not in columns:
                raise RuntimeError(
                    f"Required original column is missing: {name}"
                )

        # Save original records for integrity comparison.
        original_rows = conn.execute("""
            SELECT token_id, user_id, status,
                   created_at, readiness, counter
            FROM tokens
            ORDER BY token_id
        """).fetchall()

        if len(original_rows) != EXPECTED_RECORDS:
            raise RuntimeError(
                f"Expected {EXPECTED_RECORDS} records, "
                f"but found {len(original_rows)}. "
                "Migration stopped."
            )

        print("Records before migration:", len(original_rows))

        # Validate all existing timestamps before modifying anything.
        invalid_timestamps = conn.execute("""
            SELECT token_id, created_at
            FROM tokens
            WHERE created_at IS NULL
               OR unixepoch(created_at) IS NULL
        """).fetchall()

        if invalid_timestamps:
            raise RuntimeError(
                f"Invalid timestamps found: {invalid_timestamps}"
            )

        # Add only columns that do not already exist.
        columns = get_columns(conn)

        if "priority" not in columns:
            conn.execute("""
                ALTER TABLE tokens
                ADD COLUMN priority INTEGER NOT NULL DEFAULT 5
            """)
            print("Added priority column.")

        if "joined_at" not in columns:
            conn.execute("""
                ALTER TABLE tokens
                ADD COLUMN joined_at INTEGER
            """)
            print("Added joined_at column.")

        if "ready_at" not in columns:
            conn.execute("""
                ALTER TABLE tokens
                ADD COLUMN ready_at INTEGER
            """)
            print("Added ready_at column.")

        # Backfill only NULL values.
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

        # Verify schema definitions.
        columns = get_columns(conn)

        priority_info = columns["priority"]

        if priority_info[2].upper() != "INTEGER":
            raise RuntimeError("priority must have INTEGER type.")

        if priority_info[3] != 1:
            raise RuntimeError("priority must be NOT NULL.")

        if str(priority_info[4]).strip("'\"") != "5":
            raise RuntimeError(
                "priority must have DEFAULT 5."
            )

        for name in ("joined_at", "ready_at"):
            if columns[name][2].upper() != "INTEGER":
                raise RuntimeError(
                    f"{name} must have INTEGER type."
                )

        # Verify record count.
        after_count = conn.execute(
            "SELECT COUNT(*) FROM tokens"
        ).fetchone()[0]

        if after_count != EXPECTED_RECORDS:
            raise RuntimeError(
                f"Expected {EXPECTED_RECORDS} records after migration; "
                f"found {after_count}."
            )

        # Verify all new fields are populated.
        null_counts = conn.execute("""
            SELECT
                SUM(priority IS NULL),
                SUM(joined_at IS NULL),
                SUM(ready_at IS NULL)
            FROM tokens
        """).fetchone()

        if any(value != 0 for value in null_counts):
            raise RuntimeError(
                f"NULL values remain in new columns: {null_counts}"
            )

        # For this original database, every priority should be 5.
        priority_values = conn.execute("""
            SELECT COUNT(*)
            FROM tokens
            WHERE priority != 5
        """).fetchone()[0]

        if priority_values != 0:
            raise RuntimeError(
                "Unexpected priority values found."
            )

        # Verify timestamps are valid.
        invalid_new_timestamps = conn.execute("""
            SELECT COUNT(*)
            FROM tokens
            WHERE joined_at <= 0
               OR ready_at <= 0
        """).fetchone()[0]

        if invalid_new_timestamps != 0:
            raise RuntimeError(
                "Invalid or missing migrated timestamps found."
            )

        # Verify original fields are unchanged.
        after_rows = conn.execute("""
            SELECT token_id, user_id, status,
                   created_at, readiness, counter
            FROM tokens
            ORDER BY token_id
        """).fetchall()

        if original_rows != after_rows:
            raise RuntimeError(
                "Original token records changed during migration."
            )

        # All checks passed. Commit the migration.
        conn.commit()

        print("\nMIGRATION SUCCESSFUL")
        print("Records after migration:", after_count)
        print("Priority values: all 5")
        print("joined_at: all populated")
        print("ready_at: all populated")
        print("Original token data: unchanged")
        print("\nFinal schema:")

        for name, info in get_columns(conn).items():
            print(
                f"{name}: type={info[2]}, "
                f"not_null={info[3]}, default={info[4]}"
            )

        return True

    except Exception as exc:
        if conn is not None and conn.in_transaction:
            conn.rollback()

        print("\nMIGRATION FAILED")
        print("Transaction rolled back.")
        print("Reason:", exc)

        return False

    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Safely migrate the SmartQ SQLite database."
    )

    parser.add_argument(
        "database_path",
        help="Path to an existing database file."
    )

    args = parser.parse_args()

    success = migrate_database(args.database_path)

    sys.exit(0 if success else 1)
