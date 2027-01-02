import sqlite3


class StudentDatabaseProcessor:
    """SQLite-backed student records."""

    def __init__(self, database_name):
        self.database_name = database_name

    def create_student_table(self):
        with sqlite3.connect(self.database_name) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS students "
                "(id INTEGER PRIMARY KEY, name TEXT, age INTEGER, grade INTEGER)"
            )

    def insert_student(self, student_data):
        self.create_student_table()
        with sqlite3.connect(self.database_name) as connection:
            connection.execute(
                "INSERT INTO students (name, age, grade) VALUES (?, ?, ?)",
                (student_data["name"], student_data.get("age"), student_data.get("grade")),
            )

    def search_student_by_name(self, name):
        self.create_student_table()
        with sqlite3.connect(self.database_name) as connection:
            rows = connection.execute("SELECT * FROM students WHERE name = ?", (name,)).fetchall()
        return rows or None

    def delete_student_by_name(self, name):
        self.create_student_table()
        with sqlite3.connect(self.database_name) as connection:
            connection.execute("DELETE FROM students WHERE name = ?", (name,))
