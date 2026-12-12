import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "officehours.db")
VALID_STATUSES = ("Pending", "Confirmed", "Completed", "Cancelled")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_database():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS faculty_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                department TEXT NOT NULL,
                office_room TEXT NOT NULL,
                office_hours TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                faculty_id INTEGER NOT NULL,
                student_name TEXT NOT NULL,
                student_id TEXT NOT NULL,
                appointment_date TEXT NOT NULL,
                time_slot TEXT NOT NULL,
                purpose TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (faculty_id) REFERENCES faculty_members(id) ON DELETE CASCADE
            )
            """
        )

        existing = conn.execute("SELECT COUNT(*) FROM faculty_members").fetchone()[0]
        if existing == 0:
            seed_faculty = [
                ("Dr. Nora Al-Harbi", "Software Engineering", "Bldg C - Room 204", "Sun & Tue | 10:00 AM - 12:00 PM"),
                ("Dr. Khalid Al-Zahrani", "Computer Science", "Bldg A - Room 112", "Mon & Wed | 1:00 PM - 3:00 PM"),
                ("Dr. Maha Al-Ghamdi", "Information Systems", "Bldg B - Room 308", "Sun & Thu | 11:00 AM - 1:00 PM"),
            ]
            conn.executemany(
                "INSERT INTO faculty_members (full_name, department, office_room, office_hours) VALUES (?, ?, ?, ?)",
                seed_faculty,
            )
        conn.commit()
    return DB_PATH


def list_faculty():
    with get_connection() as conn:
        return conn.execute("SELECT * FROM faculty_members ORDER BY id DESC").fetchall()


def add_faculty(full_name, department, office_room, office_hours):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO faculty_members (full_name, department, office_room, office_hours) VALUES (?, ?, ?, ?)",
            (full_name.strip(), department.strip(), office_room.strip(), office_hours.strip()),
        )
        conn.commit()


def delete_faculty(faculty_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM faculty_members WHERE id = ?", (faculty_id,))
        conn.commit()


def list_appointments(status_filter="", search_query=""):
    sql = """
        SELECT a.*, f.full_name AS faculty_name, f.department, f.office_room
        FROM appointments a
        JOIN faculty_members f ON a.faculty_id = f.id
        WHERE 1 = 1
    """
    params = []
    if status_filter and status_filter in VALID_STATUSES:
        sql += " AND a.status = ?"
        params.append(status_filter)
    if search_query.strip():
        q = f"%{search_query.strip()}%"
        sql += " AND (a.student_name LIKE ? OR a.student_id LIKE ? OR f.full_name LIKE ? OR a.purpose LIKE ?)"
        params.extend([q, q, q, q])
    sql += " ORDER BY a.id DESC"
    with get_connection() as conn:
        return conn.execute(sql, params).fetchall()


def create_appointment(faculty_id, student_name, student_id, appointment_date, time_slot, purpose):
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO appointments (faculty_id, student_name, student_id, appointment_date, time_slot, purpose, status)
            VALUES (?, ?, ?, ?, ?, ?, 'Pending')
            """,
            (int(faculty_id), student_name.strip(), student_id.strip(), appointment_date.strip(), time_slot.strip(), purpose.strip()),
        )
        conn.commit()


def update_appointment_status(appointment_id, new_status):
    if new_status not in VALID_STATUSES:
        return
    with get_connection() as conn:
        conn.execute("UPDATE appointments SET status = ? WHERE id = ?", (new_status, appointment_id))
        conn.commit()


def delete_appointment(appointment_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM appointments WHERE id = ?", (appointment_id,))
        conn.commit()


def get_booking_stats():
    with get_connection() as conn:
        rows = conn.execute("SELECT status, COUNT(*) AS cnt FROM appointments GROUP BY status").fetchall()
    counts = {row["status"]: row["cnt"] for row in rows}
    total = sum(counts.values())
    return {
        "total": total,
        "pending": counts.get("Pending", 0),
        "confirmed": counts.get("Confirmed", 0),
        "completed": counts.get("Completed", 0),
        "cancelled": counts.get("Cancelled", 0),
    }


if __name__ == "__main__":
    db_file = init_database()
    print(f"OfficeHours database ready at: {db_file}")