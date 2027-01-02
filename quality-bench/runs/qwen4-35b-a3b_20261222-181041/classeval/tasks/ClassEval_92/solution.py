import sqlite3


class UserLoginDB:
    """
    This is a database management class for user login verification, providing functions for inserting user information, searching user information, deleting user information, and validating user login.
    """

    def __init__(self, db_name):
        """
        Initializes the UserLoginDB object with the specified database name.
        """
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()

    def create_table(self):
        """
        Create the users table if it does not exist.
        """
        self.cursor.execute(
            'CREATE TABLE IF NOT EXISTS users (username TEXT, password TEXT)'
        )
        self.connection.commit()

    def insert_user(self, username, password):
        """
        Inserts a new user into the "users" table.
        """
        self.cursor.execute(
            'INSERT INTO users (username, password) VALUES (?, ?)',
            (username, password),
        )
        self.connection.commit()

    def search_user_by_username(self, username):
        """
        Searches for users in the "users" table by username.
        """
        self.cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        return self.cursor.fetchall()

    def delete_user_by_username(self, username):
        """
        Deletes a user from the "users" table by username.
        """
        self.cursor.execute('DELETE FROM users WHERE username = ?', (username,))
        self.connection.commit()

    def validate_user_login(self, username, password):
        """
        Determine whether the user can log in.
        """
        self.cursor.execute(
            'SELECT * FROM users WHERE username = ? AND password = ?',
            (username, password),
        )
        return len(self.cursor.fetchall()) > 0