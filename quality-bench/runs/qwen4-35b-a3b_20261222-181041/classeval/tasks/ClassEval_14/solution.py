import sqlite3


class BookManagementDB:
    """
    This is a database class as a book management system, used to handle the operations of adding, removing, updating, and searching books.
    """

    def __init__(self, db_name):
        """
        Initializes the class by creating a database connection and cursor,
        and creates the book table if it does not already exist.
        """
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        """
        Creates the book table in the database if it does not already exist.
        """
        self.cursor.execute(
            '''CREATE TABLE IF NOT EXISTS book (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                author TEXT,
                is_free INTEGER
            )'''
        )
        self.connection.commit()

    def add_book(self, title, author):
        """
        Adds a book to the database with the specified title and author,
        setting its availability to 1 as free to borrow.
        """
        self.cursor.execute(
            'INSERT INTO book (title, author, is_free) VALUES (?, ?, 1)',
            (title, author),
        )
        self.connection.commit()

    def remove_book(self, book_id):
        """
        Removes a book from the database based on the given book ID.
        """
        self.cursor.execute('DELETE FROM book WHERE id = ?', (book_id,))
        self.connection.commit()

    def borrow_book(self, book_id):
        """
        Marks a book as borrowed in the database based on the given book ID.
        """
        self.cursor.execute('UPDATE book SET is_free = 0 WHERE id = ?', (book_id,))
        self.connection.commit()

    def return_book(self, book_id):
        """
        Marks a book as returned in the database based on the given book ID.
        """
        self.cursor.execute('UPDATE book SET is_free = 1 WHERE id = ?', (book_id,))
        self.connection.commit()

    def search_books(self):
        """
        Retrieves all books from the database and returns their information.
        """
        self.cursor.execute('SELECT * FROM book')
        return self.cursor.fetchall()