
import sqlite3

DB_NAME = "eduai.db"


def connect():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            class_name TEXT NOT NULL,
            email TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT NOT NULL,
            class_name TEXT NOT NULL,
            description TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS grades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            subject TEXT NOT NULL,
            grade REAL NOT NULL,
            date TEXT,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    """)

    conn.commit()
    conn.close()


def add_student(name, class_name, email):
    conn = connect()
    conn.execute(
        "INSERT INTO students (name, class_name, email) VALUES (?, ?, ?)",
        (name, class_name, email)
    )
    conn.commit()
    conn.close()


def get_students():
    conn = connect()
    data = conn.execute(
        "SELECT id, name, class_name, email FROM students"
    ).fetchall()
    conn.close()
    return data


def delete_student(student_id):
    conn = connect()
    conn.execute("DELETE FROM grades WHERE student_id = ?", (student_id,))
    conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()


def add_lesson(title, subject, class_name, description):
    conn = connect()
    conn.execute(
        """INSERT INTO lessons
        (title, subject, class_name, description)
        VALUES (?, ?, ?, ?)""",
        (title, subject, class_name, description)
    )
    conn.commit()
    conn.close()


def get_lessons():
    conn = connect()
    data = conn.execute(
        "SELECT id, title, subject, class_name, description FROM lessons"
    ).fetchall()
    conn.close()
    return data


def delete_lesson(lesson_id):
    conn = connect()
    conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
    conn.commit()
    conn.close()


def add_grade(student_id, subject, grade, date):
    conn = connect()
    conn.execute(
        """INSERT INTO grades
        (student_id, subject, grade, date)
        VALUES (?, ?, ?, ?)""",
        (student_id, subject, grade, date)
    )
    conn.commit()
    conn.close()


def get_grades():
    conn = connect()
    data = conn.execute("""
        SELECT grades.id, students.name, grades.subject,
               grades.grade, grades.date, students.class_name
        FROM grades
        JOIN students ON grades.student_id = students.id
    """).fetchall()
    conn.close()
    return data
