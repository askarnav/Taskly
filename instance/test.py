import sqlite3

comnn = sqlite3.connect('users.db')
cur = comnn.cursor()
cur.execute("""
    CREATE TABLE IF NOT EXISTS tasks (
        id SERIAL PRIMARY KEY,
        title TEXT NOT NULL,
        status VARCHAR(50) DEFAULT 'Pending',
        user_id INTEGER NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
""")