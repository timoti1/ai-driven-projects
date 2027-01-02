import sqlite3


class DatabaseProcessor:
    """
    This is a class for processing a database, supporting to create tables, insert data into the database, search for data based on name, and delete data from the database.
    """

    def __init__(self, database_name):
        """
        Initialize database name of database processor
        """
        self.database_name = database_name

    def _connect(self):
        return sqlite3.connect(self.database_name)

    def _name_column(self, cursor, table_name):
        """Return the name of the text column used to look rows up by name."""
        try:
            cursor.execute(f'PRAGMA table_info({table_name})')
            cols = cursor.fetchall()
        except sqlite3.Error:
            return 'name'
        names = [c[1] for c in cols]
        if 'name' in names:
            return 'name'
        for c in cols:
            if str(c[2]).upper() == 'TEXT':
                return c[1]
        if len(names) > 1:
            return names[1]
        return 'name'

    def create_table(self, table_name, key1, key2):
        """
        Create a new table in the database if it doesn't exist.
        And make id (INTEGER) as PRIMARY KEY, make key1 as TEXT, key2 as INTEGER
        :param table_name: str, the name of the table to create.
        :param key1: str, the name of the first column in the table.
        :param key2: str, the name of the second column in the table.
        >>> db.create_table('user', 'name', 'age')
        """
        conn = self._connect()
        cursor = conn.cursor()
        try:
            cursor.execute(
                f'''CREATE TABLE IF NOT EXISTS {table_name}
                    (id INTEGER PRIMARY KEY, {key1} TEXT, {key2} INTEGER)'''
            )
            conn.commit()
        finally:
            conn.close()
        return None

    def insert_into_database(self, table_name, data):
        """
        Insert data into the specified table in the database.
        :param table_name: str, the name of the table to insert data into.
        :param data: list, a list of dictionaries where each dictionary represents a row of data.
        >>> db.insert_into_database('user', [
                {'name': 'John', 'age': 25},
                {'name': 'Alice', 'age': 30}
            ])
        """
        if not data:
            return None
        columns = list(data[0].keys())
        conn = self._connect()
        cursor = conn.cursor()
        try:
            placeholders = ', '.join(['?'] * len(columns))
            col_sql = ', '.join(columns)
            for row in data:
                values = [row.get(col) for col in columns]
                cursor.execute(
                    f'INSERT INTO {table_name} ({col_sql}) VALUES ({placeholders})',
                    values
                )
            conn.commit()
        finally:
            conn.close()
        return None

    def search_database(self, table_name, name):
        """
        Search the specified table in the database for rows with a matching name.
        :param table_name: str, the name of the table to search.
        :param name: str, the name to search for.
        :return: list, a list of tuples representing the rows with matching name, if any;
                    otherwise, returns None.
        >>> db.search_database('user', 'John')
        [(1, 'John', 25)]
        """
        conn = self._connect()
        cursor = conn.cursor()
        try:
            col = self._name_column(cursor, table_name)
            cursor.execute(f'SELECT * FROM {table_name} WHERE {col} = ?', (name,))
            rows = cursor.fetchall()
            if rows:
                return rows
            return None
        except sqlite3.Error:
            return None
        finally:
            conn.close()

    def delete_from_database(self, table_name, name):
        """
        Delete rows from the specified table in the database with a matching name.
        :param table_name: str, the name of the table to delete rows from.
        :param name: str, the name to match for deletion.
        >>> db.delete_from_database('user', 'John')
        """
        conn = self._connect()
        cursor = conn.cursor()
        try:
            col = self._name_column(cursor, table_name)
            cursor.execute(f'DELETE FROM {table_name} WHERE {col} = ?', (name,))
            conn.commit()
        finally:
            conn.close()
        return None
