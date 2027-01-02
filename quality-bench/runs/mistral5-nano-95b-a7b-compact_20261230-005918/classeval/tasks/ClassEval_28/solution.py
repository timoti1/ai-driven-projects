import sqlite3


class DatabaseProcessor:
    """A small SQLite-backed database processor."""

    def __init__(self, database_name):
        self.database_name = database_name
        self._key_columns = {}

    @staticmethod
    def _identifier(name):
        return '"' + str(name).replace('"', '""') + '"'

    def create_table(self, table_name, key1, key2):
        """Create a table with an integer id and the two supplied columns."""
        table = self._identifier(table_name)
        with sqlite3.connect(self.database_name) as connection:
            connection.execute(
                f"CREATE TABLE IF NOT EXISTS {table} "
                f"(id INTEGER PRIMARY KEY, {self._identifier(key1)} TEXT, "
                f"{self._identifier(key2)} INTEGER)"
            )
        self._key_columns[table_name] = key1

    def insert_into_database(self, table_name, data):
        """Insert each dictionary in data as a row."""
        columns = list(data[0].keys()) if data else []
        placeholders = ", ".join("?" for _ in columns)
        column_sql = ", ".join(self._identifier(column) for column in columns)
        sql = f"INSERT INTO {self._identifier(table_name)} ({column_sql}) VALUES ({placeholders})"
        with sqlite3.connect(self.database_name) as connection:
            connection.executemany(sql, ([row[column] for column in columns] for row in data))

    def search_database(self, table_name, name):
        """Return rows whose first text column matches name, or None."""
        key = self._key_columns.get(table_name, "name")
        sql = f"SELECT * FROM {self._identifier(table_name)} WHERE {self._identifier(key)} = ?"
        with sqlite3.connect(self.database_name) as connection:
            rows = connection.execute(sql, (name,)).fetchall()
        return rows or None

    def delete_from_database(self, table_name, name):
        """Delete all rows whose first text column matches name."""
        key = self._key_columns.get(table_name, "name")
        sql = f"DELETE FROM {self._identifier(table_name)} WHERE {self._identifier(key)} = ?"
        with sqlite3.connect(self.database_name) as connection:
            connection.execute(sql, (name,))
