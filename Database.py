import sqlite3

DB_PATH = "travel_planner.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables if they don't exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            google_id TEXT UNIQUE NOT NULL,
            name TEXT,
            email TEXT,
            picture TEXT,
            created_at TEXT DEFAULT (datetime('now'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS trips (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            from_city TEXT,
            dest_city TEXT,
            date_from TEXT,
            date_to TEXT,
            interests TEXT,
            plan_text TEXT,
            city_text TEXT,
            guide_text TEXT,
            created_at TEXT DEFAULT (datetime('now')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ DB initialised")


def upsert_user(google_id, name, email, picture):
    """Insert or update a user. Returns the user row."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (google_id, name, email, picture)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(google_id) DO UPDATE SET
            name=excluded.name,
            email=excluded.email,
            picture=excluded.picture
    """, (google_id, name, email, picture))
    conn.commit()
    cursor.execute("SELECT * FROM users WHERE google_id = ?", (google_id,))
    user = cursor.fetchone()
    conn.close()
    print(f"✅ User upserted: {name} (id={user['id']})")
    return user


def save_trip(user_id, from_city, dest_city, date_from, date_to,
              interests, plan_text, city_text, guide_text):
    """Save a generated trip plan to the database."""
    print(f"💾 Saving trip — user_id={user_id}, dest={dest_city}")
    print(f"   plan_text length  : {len(plan_text or '')}")
    print(f"   city_text length  : {len(city_text or '')}")
    print(f"   guide_text length : {len(guide_text or '')}")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO trips
            (user_id, from_city, dest_city, date_from, date_to,
             interests, plan_text, city_text, guide_text)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, from_city, dest_city, date_from, date_to,
          interests, plan_text, city_text, guide_text))
    conn.commit()
    trip_id = cursor.lastrowid
    conn.close()
    print(f"✅ Trip saved with ID: {trip_id}")
    return trip_id


def get_user_trips(user_id):
    """Return all trips for a user, newest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, from_city, dest_city, date_from, date_to, interests, created_at
        FROM trips
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))
    trips = cursor.fetchall()
    conn.close()
    return trips


def get_trip_by_id(trip_id, user_id):
    """Return full trip. user_id ensures users only access their own trips."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM trips WHERE id = ? AND user_id = ?
    """, (trip_id, user_id))
    trip = cursor.fetchone()
    conn.close()
    return trip


def delete_trip(trip_id, user_id):
    """Delete a trip. user_id ensures users only delete their own trips."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM trips WHERE id = ? AND user_id = ?
    """, (trip_id, user_id))
    conn.commit()
    conn.close()
    print(f"🗑️  Trip {trip_id} deleted")

    conn.commit()
    conn.close()


def upsert_user(google_id, name, email, picture):
    """Insert or update a user. Returns the user row."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO users (google_id, name, email, picture)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(google_id) DO UPDATE SET
            name=excluded.name,
            email=excluded.email,
            picture=excluded.picture
    """, (google_id, name, email, picture))
    conn.commit()
    cursor.execute("SELECT * FROM users WHERE google_id = ?", (google_id,))
    user = cursor.fetchone()
    conn.close()
    return user


def save_trip(user_id, from_city, dest_city, date_from, date_to, interests,
              plan_text, city_text, guide_text):
    """Save a generated trip plan to the database."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO trips
            (user_id, from_city, dest_city, date_from, date_to, interests,
             plan_text, city_text, guide_text)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (user_id, from_city, dest_city, date_from, date_to, interests,
          plan_text, city_text, guide_text))
    conn.commit()
    trip_id = cursor.lastrowid
    conn.close()
    return trip_id


def get_user_trips(user_id):
    """Return all trips for a user, newest first."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, from_city, dest_city, date_from, date_to, interests, created_at
        FROM trips
        WHERE user_id = ?
        ORDER BY created_at DESC
    """, (user_id,))
    trips = cursor.fetchall()
    conn.close()
    return trips


def get_trip_by_id(trip_id, user_id):
    """Return full trip details. user_id ensures users only access their own trips."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM trips WHERE id = ? AND user_id = ?
    """, (trip_id, user_id))
    trip = cursor.fetchone()
    conn.close()
    return trip


def delete_trip(trip_id, user_id):
    """Delete a trip. user_id ensures users only delete their own trips."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM trips WHERE id = ? AND user_id = ?
    """, (trip_id, user_id))
    conn.commit()
    conn.close()