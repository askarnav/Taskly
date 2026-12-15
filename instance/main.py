import sqlite3
import pandas as pd
from sqlalchemy import create_engine

# 1. Connect to your local SQLite database
sqlite_conn = sqlite3.connect("users.db")

# 2. Connect to your Neon database
# Note: Using the non-pooled connection (without "-pooler") is recommended for schema creation/migrations
NEON_URL = "postgresql://neondb_owner:npg_27tfWaThovNn@ep-patient-silence-bib456p0.c-5.ap-southeast-1.aws.neon.tech/neondb?sslmode=require"
pg_engine = create_engine(NEON_URL)

# 3. Fetch all table names from users.db
cursor = sqlite_conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%';")
tables = [row[0] for row in cursor.fetchall()]

print(f"Found tables: {tables}")

# 4. Upload each table to Neon
for table in tables:
    print(f"Uploading '{table}'...")
    df = pd.read_sql_query(f"SELECT * FROM {table}", sqlite_conn)

    # Change if_exists="append" if you already created the empty tables in Neon
    df.to_sql(table, pg_engine, if_exists="replace", index=False)
    print(f"Successfully uploaded {len(df)} rows to '{table}'.")

sqlite_conn.close()
print("All tables migrated successfully!")
