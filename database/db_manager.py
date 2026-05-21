import sqlite3
import os

class DBManager:
    def __init__(self, db_path="database/students.db"):
        self.db_path = db_path
        # Ensure database directory exists
        db_dir = os.path.dirname(self.db_path)
        if db_dir and not os.path.exists(db_dir):
            os.makedirs(db_dir)
        self.init_db()

    def get_connection(self):
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Initialize database and create students table if not exists."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS students (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nim TEXT,
                    nama TEXT NOT NULL,
                    nilai REAL NOT NULL,
                    kelas TEXT
                )
            """)
            conn.commit()

    def add_student(self, nama, nilai, nim=None, kelas=None):
        """Add a new student to the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO students (nama, nilai, nim, kelas)
                VALUES (?, ?, ?, ?)
            """, (nama, nilai, nim, kelas))
            conn.commit()
            return cursor.lastrowid

    def add_students_bulk(self, students_list):
        """Add multiple students at once. 
        students_list is a list of tuples/lists: (nama, nilai, nim, kelas)
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany("""
                INSERT INTO students (nama, nilai, nim, kelas)
                VALUES (?, ?, ?, ?)
            """, students_list)
            conn.commit()

    def get_all_students(self):
        """Retrieve all students from the database."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nim, nama, nilai, kelas FROM students")
            rows = cursor.fetchall()
            # Convert to list of dictionaries
            students = []
            for row in rows:
                students.append({
                    "id": row[0],
                    "nim": row[1] if row[1] else "",
                    "nama": row[2],
                    "nilai": row[3],
                    "kelas": row[4] if row[4] else ""
                })
            return students

    def update_student(self, student_id, nama, nilai, nim=None, kelas=None):
        """Update student details by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE students
                SET nama = ?, nilai = ?, nim = ?, kelas = ?
                WHERE id = ?
            """, (nama, nilai, nim, kelas, student_id))
            conn.commit()
            return cursor.rowcount > 0

    def delete_student(self, student_id):
        """Delete student by ID."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
            conn.commit()
            return cursor.rowcount > 0

    def reset_db(self):
        """Delete all records from the students table."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM students")
            # Reset sqlite_sequence if exists
            try:
                cursor.execute("DELETE FROM sqlite_sequence WHERE name='students'")
            except sqlite3.OperationalError:
                pass
            conn.commit()
