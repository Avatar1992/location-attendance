# init_db.py
import sqlite3
from config import DATABASE

def init_db():
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        employee_id TEXT NOT NULL,
        timestamp TEXT NOT NULL,
        lat REAL,
        lon REAL,
        distance_meters REAL,
        status TEXT
    )
    ''')
    conn.commit()
    conn.close()
    print("Initialized DB:", DATABASE)

if __name__ == "__main__":
    init_db()

