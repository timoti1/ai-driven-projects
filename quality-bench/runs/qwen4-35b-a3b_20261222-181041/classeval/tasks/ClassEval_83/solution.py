import sqlite3


class StudentDatabaseProcessor:

    def __init__(self, database_name):
        self.database_name = database_name

    def _connect(self):
        return sqlite3.connect(self.database_name)

    def create_student_table(self):
        """
        Create the student table if it does not exist.
        """
        conn = self._connect()
        conn.execute(
            '''CREATE TABLE IF NOT EXISTS student (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                age INTEGER,
                grade TEXT
            )'''
        )
        conn.commit()
        conn.close()

    def insert_student(self, student_data):
        """
        Insert a student. student_data is a dict with keys name, age, grade.
        """
        conn = self._connect()
        conn.execute(
            'INSERT INTO student (name, age, grade) VALUES (?, ?, ?)',
            (student_data.get('name'), student_data.get('age'), student_data.get('grade')),
        )
        conn.commit()
        conn.close()

    def search_student_by_name(self, name):
        """
        Return the rows of students with the given name.
        """
        conn = self._connect()
        cur = conn.execute('SELECT * FROM student WHERE name = ?', (name,))
        rows = cur.fetchall()
        conn.close()
        return rows

    def delete_student_by_name(self, name):
        """
        Delete the students with the given name.
        """
        conn = self._connect()
        conn.execute('DELETE FROM student WHERE name = ?', (name,))
        conn.commit()
        conn.close()