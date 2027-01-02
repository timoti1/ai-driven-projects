import sqlite3
class StudentDatabaseProcessor:
    def __init__(self, database_name): self.database_name=database_name
    def create_student_table(self):
        conn=sqlite3.connect(self.database_name); conn.execute("CREATE TABLE IF NOT EXISTS students (id INTEGER PRIMARY KEY, name TEXT, age INTEGER, major TEXT)"); conn.commit(); conn.close()
    def insert_student(self, student_data):
        conn=sqlite3.connect(self.database_name)
        if isinstance(student_data, dict): conn.execute("INSERT INTO students (name, age, major) VALUES (?,?,?)", (student_data.get('name'), student_data.get('age'), student_data.get('major')))
        else: conn.execute("INSERT INTO students (name, age, major) VALUES (?,?,?)", tuple(student_data))
        conn.commit(); conn.close()
    def search_student_by_name(self, name):
        conn=sqlite3.connect(self.database_name); rows=conn.execute("SELECT * FROM students WHERE name=?", (name,)).fetchall(); conn.close(); return rows
    def delete_student_by_name(self, name):
        conn=sqlite3.connect(self.database_name); conn.execute("DELETE FROM students WHERE name=?", (name,)); conn.commit(); conn.close()
