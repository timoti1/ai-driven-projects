import sqlite3


class StudentDatabaseProcessor:
    def __init__(self, database_name):
        self.database_name = database_name

    def create_student_table(self):
        with sqlite3.connect(self.database_name) as conn:
            conn.execute(
                'CREATE TABLE IF NOT EXISTS students '
                '(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, age INTEGER)'
            )

    def insert_student(self, student_data):
        columns = list(student_data)
        with sqlite3.connect(self.database_name) as conn:
            conn.execute(
                f'INSERT INTO students ({", ".join(columns)}) VALUES ({", ".join("?" for _ in columns)})',
                tuple(student_data[column] for column in columns),
            )

    def search_student_by_name(self, name):
        with sqlite3.connect(self.database_name) as conn:
            return conn.execute('SELECT * FROM students WHERE name = ?', (name,)).fetchall()

    def delete_student_by_name(self, name):
        with sqlite3.connect(self.database_name) as conn:
            conn.execute('DELETE FROM students WHERE name = ?', (name,))
