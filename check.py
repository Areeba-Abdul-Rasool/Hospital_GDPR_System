import sqlite3
import pandas as pd

conn = sqlite3.connect("database.db")

print("\n📊 All Users in Database:")
print("=" * 50)
users_df = pd.read_sql("SELECT * FROM users", conn)
print(users_df)

print(f"\n✅ Total Users: {len(users_df)}")

conn.close()