
# Replace with your newly reset Neon connection string
neon_url =  'postgresql://neondb_owner:npg_27tfWaThovNn@ep-patient-silence-bib456p0-pooler.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require'
import os
import sqlite3
import psycopg2
from psycopg2.extras import execute_values

# 1. Connect to SQLite (Update filename if tasks is in a separate .db file)
base_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(base_dir, "users.db")

sqlite_conn = sqlite3.connect(db_path)
sqlite_cur = sqlite_conn.cursor()

# 2. Paste your Neon connection string
# neon_url = "PASTE_YOUR_ACTUAL_NEON_CONNECTION_STRING_HERE"

pg_conn = psycopg2.connect(neon_url)
pg_cur = pg_conn.cursor()

# 3. Fetch data from SQLite
sqlite_cur.execute("SELECT id, title, status, user_id FROM tasks")
rows = sqlite_cur.fetchall()

# 4. Create the tasks table in Neon with the foreign key
pg_cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        status TEXT,
        user_id INTEGER REFERENCES taskly_users(id) ON DELETE CASCADE
    );
""")

# 5. Insert rows and sync the ID counter
if rows:
    insert_query = """
        INSERT INTO tasks (id, title, status, user_id) 
        VALUES %s 
        ON CONFLICT (id) DO NOTHING
    """
    execute_values(pg_cur, insert_query, rows)

    pg_cur.execute("""
        SELECT setval(pg_get_serial_sequence('tasks', 'id'), coalesce(max(id), 1)) 
        FROM tasks;
    """)

pg_conn.commit()
print(f"Tasks table ready in Neon. Migrated {len(rows)} rows.")

sqlite_conn.close()
pg_conn.close()
