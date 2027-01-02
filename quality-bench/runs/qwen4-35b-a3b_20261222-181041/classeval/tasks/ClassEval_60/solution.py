import sqlite3


class MovieTicketDB:

    def __init__(self, db_name):
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        """
        Create the ticket table if it does not exist.
        """
        self.cursor.execute(
            '''CREATE TABLE IF NOT EXISTS ticket (
                ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
                movie_name TEXT,
                theater_name TEXT,
                seat_number TEXT,
                customer_name TEXT
            )'''
        )
        self.connection.commit()

    def insert_ticket(self, movie_name, theater_name, seat_number, customer_name):
        """
        Insert a ticket into the database.
        """
        self.cursor.execute(
            'INSERT INTO ticket (movie_name, theater_name, seat_number, customer_name) VALUES (?, ?, ?, ?)',
            (movie_name, theater_name, seat_number, customer_name),
        )
        self.connection.commit()

    def search_tickets_by_customer(self, customer_name):
        """
        Return all tickets of a customer.
        """
        self.cursor.execute('SELECT * FROM ticket WHERE customer_name = ?', (customer_name,))
        return self.cursor.fetchall()

    def delete_ticket(self, ticket_id):
        """
        Delete a ticket by its id.
        """
        self.cursor.execute('DELETE FROM ticket WHERE ticket_id = ?', (ticket_id,))
        self.connection.commit()