"""
SQLite persistence layer for the Smart Campus Resource Booking System.
Stores users, campuses, resources, and bookings between program runs.
"""

import sqlite3
import hashlib
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "campus_booking.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def initialise_database():
    """Create tables and seed default campuses, resources, and demo accounts."""
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT UNIQUE NOT NULL,
            password    TEXT NOT NULL,
            full_name   TEXT NOT NULL,
            role        TEXT NOT NULL CHECK(role IN ('Lecturer', 'Campus Administrator', 'System Operator')),
            campus_id   INTEGER,
            FOREIGN KEY (campus_id) REFERENCES campuses(campus_id)
        );

        CREATE TABLE IF NOT EXISTS campuses (
            campus_id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT UNIQUE NOT NULL,
            location        TEXT NOT NULL,
            policy_key      TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS resources (
            resource_id     INTEGER PRIMARY KEY AUTOINCREMENT,
            campus_id       INTEGER NOT NULL,
            resource_code   TEXT NOT NULL,
            name            TEXT NOT NULL,
            resource_type   TEXT NOT NULL,
            description     TEXT,
            UNIQUE(campus_id, resource_code),
            FOREIGN KEY (campus_id) REFERENCES campuses(campus_id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS bookings (
            booking_id      INTEGER PRIMARY KEY AUTOINCREMENT,
            resource_id     INTEGER NOT NULL,
            user_id         INTEGER NOT NULL,
            campus_id       INTEGER NOT NULL,
            booking_date    TEXT NOT NULL,
            start_time      TEXT NOT NULL,
            duration_hours  REAL NOT NULL,
            status          TEXT NOT NULL DEFAULT 'active'
                            CHECK(status IN ('active', 'cancelled')),
            created_at      TEXT NOT NULL,
            FOREIGN KEY (resource_id) REFERENCES resources(resource_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (campus_id) REFERENCES campuses(campus_id)
        );
        """
    )
    conn.commit()

    # Seed campuses if empty
    cur.execute("SELECT COUNT(*) AS c FROM campuses")
    if cur.fetchone()["c"] == 0:
        campuses = [
            ("Johannesburg", "Johannesburg, Gauteng", "johannesburg"),
            ("Cape Town", "Cape Town, Western Cape", "cape_town"),
            ("Durban", "Durban, KwaZulu-Natal", "durban"),
        ]
        cur.executemany(
            "INSERT INTO campuses (name, location, policy_key) VALUES (?, ?, ?)",
            campuses,
        )
        conn.commit()

    # Seed demo users if empty
    cur.execute("SELECT COUNT(*) AS c FROM users")
    if cur.fetchone()["c"] == 0:
        cur.execute("SELECT campus_id, name FROM campuses")
        campus_map = {row["name"]: row["campus_id"] for row in cur.fetchall()}

        demo_users = [
            ("lecturer", hash_password("lecturer123"), "Thabo Molefe", "Lecturer", None),
            (
                "admin_jhb",
                hash_password("admin123"),
                "Admin Johannesburg",
                "Campus Administrator",
                campus_map["Johannesburg"],
            ),
            (
                "admin_cpt",
                hash_password("admin123"),
                "Admin Cape Town",
                "Campus Administrator",
                campus_map["Cape Town"],
            ),
            (
                "admin_dbn",
                hash_password("admin123"),
                "Admin Durban",
                "Campus Administrator",
                campus_map["Durban"],
            ),
            (
                "operator",
                hash_password("operator123"),
                "System Operator",
                "System Operator",
                None,
            ),
        ]
        cur.executemany(
            """
            INSERT INTO users (username, password, full_name, role, campus_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            demo_users,
        )
        conn.commit()

    # Seed sample resources if empty
    cur.execute("SELECT COUNT(*) AS c FROM resources")
    if cur.fetchone()["c"] == 0:
        cur.execute("SELECT campus_id, name FROM campuses")
        campus_map = {row["name"]: row["campus_id"] for row in cur.fetchall()}

        sample_resources = [
            (campus_map["Johannesburg"], "JHB-LAB-01", "Computer Lab A", "Computer Laboratory", "40 workstations"),
            (campus_map["Johannesburg"], "JHB-PRJ-01", "Multimedia Projector 1", "Projector", "HD projector for Room 101"),
            (campus_map["Johannesburg"], "JHB-SEM-01", "Seminar Room East", "Seminar Room", "Seats 30"),
            (campus_map["Cape Town"], "CPT-LAB-01", "Computer Lab B", "Computer Laboratory", "35 workstations"),
            (campus_map["Cape Town"], "CPT-PRJ-01", "Presentation Kit", "Presentation Equipment", "Projector + speakers"),
            (campus_map["Cape Town"], "CPT-SEM-01", "Seminar Room West", "Seminar Room", "Seats 25"),
            (campus_map["Durban"], "DBN-LAB-01", "Computer Lab C", "Computer Laboratory", "30 workstations"),
            (campus_map["Durban"], "DBN-PRJ-01", "Multimedia Projector 2", "Projector", "4K projector"),
            (campus_map["Durban"], "DBN-SEM-01", "Seminar Room North", "Seminar Room", "Seats 40"),
        ]
        cur.executemany(
            """
            INSERT INTO resources (campus_id, resource_code, name, resource_type, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            sample_resources,
        )
        conn.commit()

    conn.close()


# ---------- User operations ----------

def create_user(username, password, full_name, role, campus_id=None):
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO users (username, password, full_name, role, campus_id)
            VALUES (?, ?, ?, ?, ?)
            """,
            (username, hash_password(password), full_name, role, campus_id),
        )
        conn.commit()
        return True, "Account registered successfully."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()
    cur = conn.execute(
        "SELECT * FROM users WHERE username = ? AND password = ?",
        (username, hash_password(password)),
    )
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def get_user_by_id(user_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- Campus operations ----------

def get_all_campuses():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM campuses ORDER BY name").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_campus_by_id(campus_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM campuses WHERE campus_id = ?", (campus_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ---------- Resource operations ----------

def get_resources_by_campus(campus_id):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT * FROM resources
        WHERE campus_id = ?
        ORDER BY resource_code
        """,
        (campus_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_resource_by_id(resource_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM resources WHERE resource_id = ?", (resource_id,)).fetchone()
    conn.close()
    return dict(row) if row else None


def add_resource(campus_id, resource_code, name, resource_type, description=""):
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO resources (campus_id, resource_code, name, resource_type, description)
            VALUES (?, ?, ?, ?, ?)
            """,
            (campus_id, resource_code.strip().upper(), name, resource_type, description),
        )
        conn.commit()
        return True, "Resource added successfully."
    except sqlite3.IntegrityError:
        return False, "Duplicate resource code for this campus. Entry rejected."
    finally:
        conn.close()


def update_resource(resource_id, name, resource_type, description):
    conn = get_connection()
    conn.execute(
        """
        UPDATE resources
        SET name = ?, resource_type = ?, description = ?
        WHERE resource_id = ?
        """,
        (name, resource_type, description, resource_id),
    )
    conn.commit()
    conn.close()
    return True, "Resource updated successfully."


def remove_resource(resource_id):
    conn = get_connection()
    active = conn.execute(
        """
        SELECT COUNT(*) AS c FROM bookings
        WHERE resource_id = ? AND status = 'active'
          AND booking_date || ' ' || start_time >= datetime('now', 'localtime')
        """,
        (resource_id,),
    ).fetchone()["c"]
    if active > 0:
        conn.close()
        return False, "Cannot remove resource with active future bookings."

    conn.execute("DELETE FROM resources WHERE resource_id = ?", (resource_id,))
    conn.commit()
    conn.close()
    return True, "Resource removed successfully."


# ---------- Booking operations ----------

def _booking_end_minutes(start_time: str, duration_hours: float) -> int:
    """Convert start HH:MM + duration to end time as minutes from midnight."""
    h, m = map(int, start_time.split(":"))
    return h * 60 + m + int(duration_hours * 60)


def _booking_start_minutes(start_time: str) -> int:
    h, m = map(int, start_time.split(":"))
    return h * 60 + m


def has_overlapping_booking(resource_id, booking_date, start_time, duration_hours, exclude_booking_id=None):
    """Return True if the proposed slot overlaps an active booking for the resource."""
    conn = get_connection()
    query = """
        SELECT booking_id, start_time, duration_hours FROM bookings
        WHERE resource_id = ? AND booking_date = ? AND status = 'active'
    """
    params = [resource_id, booking_date]
    if exclude_booking_id:
        query += " AND booking_id != ?"
        params.append(exclude_booking_id)

    rows = conn.execute(query, params).fetchall()
    conn.close()

    new_start = _booking_start_minutes(start_time)
    new_end = _booking_end_minutes(start_time, duration_hours)

    for row in rows:
        existing_start = _booking_start_minutes(row["start_time"])
        existing_end = _booking_end_minutes(row["start_time"], row["duration_hours"])
        # Overlap if intervals intersect
        if new_start < existing_end and new_end > existing_start:
            return True
    return False


def create_booking(resource_id, user_id, campus_id, booking_date, start_time, duration_hours):
    if has_overlapping_booking(resource_id, booking_date, start_time, duration_hours):
        return False, "Overlapping booking detected. Resource is already booked for that time."

    conn = get_connection()
    conn.execute(
        """
        INSERT INTO bookings
            (resource_id, user_id, campus_id, booking_date, start_time, duration_hours, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?, 'active', ?)
        """,
        (
            resource_id,
            user_id,
            campus_id,
            booking_date,
            start_time,
            duration_hours,
            datetime.now().isoformat(timespec="seconds"),
        ),
    )
    conn.commit()
    conn.close()
    return True, "Booking created successfully."


def cancel_booking(booking_id, user_id=None):
    """Cancel a future booking. Optional user_id restricts cancel to owner."""
    conn = get_connection()
    row = conn.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,)).fetchone()
    if not row:
        conn.close()
        return False, "Booking not found."

    if user_id is not None and row["user_id"] != user_id:
        conn.close()
        return False, "You can only cancel your own bookings."

    if row["status"] == "cancelled":
        conn.close()
        return False, "Booking is already cancelled."

    booking_dt = datetime.strptime(
        f"{row['booking_date']} {row['start_time']}", "%Y-%m-%d %H:%M"
    )
    if booking_dt <= datetime.now():
        conn.close()
        return False, "Only future bookings can be cancelled."

    conn.execute(
        "UPDATE bookings SET status = 'cancelled' WHERE booking_id = ?",
        (booking_id,),
    )
    conn.commit()
    conn.close()
    return True, "Booking cancelled successfully."


def get_bookings_for_user(user_id, status=None):
    conn = get_connection()
    query = """
        SELECT b.*, r.name AS resource_name, r.resource_code, c.name AS campus_name
        FROM bookings b
        JOIN resources r ON b.resource_id = r.resource_id
        JOIN campuses c ON b.campus_id = c.campus_id
        WHERE b.user_id = ?
    """
    params = [user_id]
    if status:
        query += " AND b.status = ?"
        params.append(status)
    query += " ORDER BY b.booking_date DESC, b.start_time DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_bookings_for_campus(campus_id, status=None):
    conn = get_connection()
    query = """
        SELECT b.*, r.name AS resource_name, r.resource_code,
               u.full_name AS lecturer_name, u.username
        FROM bookings b
        JOIN resources r ON b.resource_id = r.resource_id
        JOIN users u ON b.user_id = u.user_id
        WHERE b.campus_id = ?
    """
    params = [campus_id]
    if status:
        query += " AND b.status = ?"
        params.append(status)
    query += " ORDER BY b.booking_date DESC, b.start_time DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_all_bookings(status=None):
    conn = get_connection()
    query = """
        SELECT b.*, r.name AS resource_name, r.resource_code,
               u.full_name AS lecturer_name, c.name AS campus_name
        FROM bookings b
        JOIN resources r ON b.resource_id = r.resource_id
        JOIN users u ON b.user_id = u.user_id
        JOIN campuses c ON b.campus_id = c.campus_id
    """
    params = []
    if status:
        query += " WHERE b.status = ?"
        params.append(status)
    query += " ORDER BY b.booking_date DESC, b.start_time DESC"
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_resource_availability(campus_id, booking_date):
    """
    Return list of resources for a campus with busy slots on the given date.
    Used by the GUI for real-time availability display.
    """
    resources = get_resources_by_campus(campus_id)
    conn = get_connection()
    result = []
    for res in resources:
        bookings = conn.execute(
            """
            SELECT start_time, duration_hours, u.full_name
            FROM bookings b
            JOIN users u ON b.user_id = u.user_id
            WHERE b.resource_id = ? AND b.booking_date = ? AND b.status = 'active'
            ORDER BY b.start_time
            """,
            (res["resource_id"], booking_date),
        ).fetchall()
        busy = [
            {
                "start_time": b["start_time"],
                "duration_hours": b["duration_hours"],
                "booked_by": b["full_name"],
            }
            for b in bookings
        ]
        result.append({**res, "busy_slots": busy, "is_fully_free": len(busy) == 0})
    conn.close()
    return result


# ---------- Reporting ----------

def campus_report(campus_id):
    """Campus-level stats: total bookings, most used resources, average duration."""
    conn = get_connection()
    total = conn.execute(
        """
        SELECT COUNT(*) AS c FROM bookings
        WHERE campus_id = ? AND status = 'active'
        """,
        (campus_id,),
    ).fetchone()["c"]

    avg_duration = conn.execute(
        """
        SELECT AVG(duration_hours) AS avg_d FROM bookings
        WHERE campus_id = ? AND status = 'active'
        """,
        (campus_id,),
    ).fetchone()["avg_d"]

    most_used = conn.execute(
        """
        SELECT r.resource_code, r.name, COUNT(*) AS booking_count
        FROM bookings b
        JOIN resources r ON b.resource_id = r.resource_id
        WHERE b.campus_id = ? AND b.status = 'active'
        GROUP BY r.resource_id
        ORDER BY booking_count DESC
        LIMIT 5
        """,
        (campus_id,),
    ).fetchall()

    conn.close()
    return {
        "total_bookings": total,
        "average_duration": round(avg_duration, 2) if avg_duration else 0,
        "most_used_resources": [dict(r) for r in most_used],
    }


def cross_campus_report():
    """Comparative usage across all campuses."""
    campuses = get_all_campuses()
    report = []
    for campus in campuses:
        stats = campus_report(campus["campus_id"])
        report.append(
            {
                "campus_id": campus["campus_id"],
                "campus_name": campus["name"],
                "location": campus["location"],
                "policy_key": campus["policy_key"],
                **stats,
            }
        )
    return report
