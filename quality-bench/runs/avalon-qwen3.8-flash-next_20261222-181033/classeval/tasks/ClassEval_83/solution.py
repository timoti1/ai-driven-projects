import sqlite3


class StudentDatabaseProcessor:
    """A small sqlite backed processor for student records."""

    def __init__(self, database_name):
        self.database_name = database_name

    def _connect(self):
        return sqlite3.connect(self.database_name)

    def create_student_table(self):
        """Create the students table (name, age, gpa) if it does not exist."""
        connection = self._connect()
        cursor = connection.cursor()
        cursor.execute(
            """CREATE TABLE IF NOT EXISTS students (
            name TEXT,
            age INTEGER,
            gpa REAL
        )"""
        )
        connection.commit()
        connection.close()
        return None

    def insert_student(self, student_data):
        """Insert one student record given as a dict or as a sequence of values."""
        connection = self._connect()
        cursor = connection.cursor()
        if isinstance(student_data, dict):
            columns = ', '.join(student_data.keys())
            placeholders = ', '.join(['?'] * len(student_data))
            cursor.execute(
                'INSERT INTO students (%s) VALUES (%s)' % (columns, placeholders),
                tuple(student_data.values()),
            )
        else:
            values = tuple(student_data)
            placeholders = ', '.join(['?'] * len(values))
            cursor.execute(
                'INSERT INTO students VALUES (%s)' % placeholders,
                values,
            )
        connection.commit()
        connection.close()
        return None

    def search_student_by_name(self, name):
        """Return all rows whose name matches the given name."""
        connection = self._connect()
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE name = ?', (name,))
        results = cursor.fetchall()
        connection.close()
        return results

    def delete_student_by_name(self, name):
        """Delete all rows whose name matches the given name."""
        connection = self._connect()
        cursor = connection.cursor()
        cursor.execute('DELETE FROM students WHERE name = ?', (name,))
        connection.commit()
        connection.close()
        return None
