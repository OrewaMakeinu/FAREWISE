import sqlite3
import os
from app.config import settings

def get_connection():
    os.makedirs(os.path.dirname(settings.DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(settings.DATABASE_PATH)
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Queries / Chat history table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ride_queries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        origin TEXT NOT NULL,
        destination TEXT NOT NULL,
        distance_km REAL,
        duration_min REAL,
        query_text TEXT,
        recommendation TEXT,
        cheapest_option TEXT
    )
    """)
    
    # Custom routes cache table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS route_cache (
        route_key TEXT PRIMARY KEY,
        origin_name TEXT,
        dest_name TEXT,
        distance_km REAL,
        duration_min REAL,
        updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    conn.commit()
    conn.close()

# Auto-initialize database on import
init_db()

def log_query(origin: str, destination: str, distance_km: float, duration_min: float, query_text: str = "", recommendation: str = "", cheapest: str = ""):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO ride_queries (origin, destination, distance_km, duration_min, query_text, recommendation, cheapest_option)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (origin, destination, distance_km, duration_min, query_text, recommendation, cheapest)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Error logging to SQLite: {e}")
