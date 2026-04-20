import sqlite3
conn = sqlite3.connect("travel_planner.db")
cursor = conn.cursor()
cursor.execute("SELECT COUNT(*) FROM users")
print(f"Total Users in DB: {cursor.fetchone()[0]}")
conn.close()