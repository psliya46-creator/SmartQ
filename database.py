
import sqlite3

def get_db_connection():
    conn = sqlite3.connect("smartq.db")
    conn.row_factory = sqlite3.Row
    return conn




def create_tables():
    conn = get_db_connection()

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
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)

    columns = conn.execute("PRAGMA table_info(tokens)").fetchall()

    if not any(column["name"] == "readiness" for column in columns):
        conn.execute(
            "ALTER TABLE tokens ADD COLUMN readiness TEXT DEFAULT 'READY'"
        )

    conn.commit()
    conn.close()




if __name__ == "__main__":
    create_tables()
    print("SmartQ database created successfully!")
