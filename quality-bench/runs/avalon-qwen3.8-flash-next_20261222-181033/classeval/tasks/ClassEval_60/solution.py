import sqlite3


class MovieTicketDB:
    """A tiny sqlite backed store for movie tickets."""

    def __init__(self, db_name):
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        """Create the tickets table if it does not exist yet."""
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_name TEXT,
                theater_name TEXT,
                seat_number,
                customer_name TEXT
            )
        ''')
        self.connection.commit()
        return None

    def insert_ticket(self, movie_name, theater_name, seat_number, customer_name):
        """Insert a new ticket and return its id."""
        self.cursor.execute(
            'INSERT INTO tickets (movie_name, theater_name, seat_number, customer_name) VALUES (?, ?, ?, ?)',
            (movie_name, theater_name, seat_number, customer_name)
        )
        self.connection.commit()
        return self.cursor.lastrowid

    def search_tickets_by_customer(self, customer_name):
        """Return all tickets of the given customer as a list of tuples."""
        self.cursor.execute(
            'SELECT * FROM tickets WHERE customer_name = ?',
            (customer_name,)
        )
        return self.cursor.fetchall()

    def delete_ticket(self, ticket_id):
        """Delete the ticket with the given id."""
        self.cursor.execute('DELETE FROM tickets WHERE id = ?', (ticket_id,))
        self.connection.commit()
        return None

    def search_tickets_by_movie(self, movie_name):
        """Return all tickets of the given movie as a list of tuples."""
        self.cursor.execute(
            'SELECT * FROM tickets WHERE movie_name = ?',
            (movie_name,)
        )
        return self.cursor.fetchall()

    def close(self):
        """Close the underlying database connection."""
        try:
            self.connection.close()
        except sqlite3.Error:
            pass
        return None
