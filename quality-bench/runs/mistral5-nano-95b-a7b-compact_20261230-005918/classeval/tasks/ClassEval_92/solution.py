import sqlite3


class UserLoginDB:
    """SQLite user login records."""

    def __init__(self, db_name):
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS users "
            "(id INTEGER PRIMARY KEY, username TEXT, password TEXT)"
        )
        self.connection.commit()

    def insert_user(self, username, password):
        self.cursor.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)", (username, password)
        )
        self.connection.commit()

    def search_user_by_username(self, username):
        return self.cursor.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchall()

    def delete_user_by_username(self, username):
        self.cursor.execute("DELETE FROM users WHERE username = ?", (username,))
        self.connection.commit()

    def validate_user_login(self, username, password):
        row = self.cursor.execute(
            "SELECT password FROM users WHERE username = ?", (username,)
        ).fetchone()
        return row is not None and row[0] == password
