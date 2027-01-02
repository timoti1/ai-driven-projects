import sqlite3
try:
    import pandas as pd
except ImportError:
    pd = None


class DatabaseProcessor:
    """
    This is a class for processing a database, supporting to create tables, insert data into the database, search for data based on name, and delete data from the database.
    """

    def __init__(self, database_name):
        """
        Initialize database name of database processor.
        """
        self.database_name = database_name

    def _connect(self):
        conn = sqlite3.connect(self.database_name)
        return conn

    @staticmethod
    def _text_column(conn, table_name):
        cur = conn.execute('PRAGMA table_info(%s)' % table_name)
        columns = cur.fetchall()
        for col in columns:
            if col[2].upper() == 'TEXT':
                return col[1]
        return columns[0][1] if columns else None

    def create_table(self, table_name, key1, key2):
        """
        Create a new table in the database if it doesn't exist.
        id is INTEGER PRIMARY KEY, key1 is TEXT, key2 is INTEGER.
        """
        conn = self._connect()
        conn.execute(
            'CREATE TABLE IF NOT EXISTS %s (id INTEGER PRIMARY KEY, %s TEXT, %s INTEGER)'
            % (table_name, key1, key2)
        )
        conn.commit()
        conn.close()

    def insert_into_database(self, table_name, data):
        """
        Insert data into the specified table. data is a list of dictionaries.
        """
        if not data:
            return
        conn = self._connect()
        columns = list(data[0].keys())
        placeholders = ', '.join(['?'] * len(columns))
        col_names = ', '.join(columns)
        rows = [tuple(row.get(col) for col in columns) for row in data]
        conn.executemany(
            'INSERT INTO %s (%s) VALUES (%s)' % (table_name, col_names, placeholders),
            rows,
        )
        conn.commit()
        conn.close()

    def search_database(self, table_name, name):
        """
        Search rows with a matching name. Returns a list of tuples or None.
        """
        conn = self._connect()
        text_col = self._text_column(conn, table_name)
        cur = conn.execute(
            'SELECT * FROM %s WHERE %s = ?' % (table_name, text_col), (name,)
        )
        rows = cur.fetchall()
        conn.close()
        if not rows:
            return None
        return rows

    def delete_from_database(self, table_name, name):
        """
        Delete rows from the specified table with a matching name.
        """
        conn = self._connect()
        text_col = self._text_column(conn, table_name)
        conn.execute('DELETE FROM %s WHERE %s = ?' % (table_name, text_col), (name,))
        conn.commit()
        conn.close()