import sqlite3
import pandas as pd


class DatabaseProcessor:
    def __init__(self, database_name):
        self.database_name = database_name

    def create_table(self, table_name, key1, key2):
        with sqlite3.connect(self.database_name) as conn:
            conn.execute(
                f'CREATE TABLE IF NOT EXISTS "{table_name}" '
                f'(id INTEGER PRIMARY KEY, "{key1}" TEXT, "{key2}" INTEGER)'
            )

    def insert_into_database(self, table_name, data):
        columns = list(data[0]) if data else []
        if not columns:
            return
        quoted_columns = ', '.join(f'"{column}"' for column in columns)
        placeholders = ', '.join('?' for _ in columns)
        rows = [tuple(row.get(column) for column in columns) for row in data]
        with sqlite3.connect(self.database_name) as conn:
            conn.executemany(
                f'INSERT INTO "{table_name}" ({quoted_columns}) VALUES ({placeholders})',
                rows,
            )

    def _name_column(self, conn, table_name):
        columns = conn.execute(f'PRAGMA table_info("{table_name}")').fetchall()
        for column in columns:
            if column[1] != 'id':
                return column[1]
        return None

    def search_database(self, table_name, name):
        with sqlite3.connect(self.database_name) as conn:
            column = self._name_column(conn, table_name)
            if column is None:
                return None
            rows = conn.execute(
                f'SELECT * FROM "{table_name}" WHERE "{column}" = ?', (name,)
            ).fetchall()
        return rows or None

    def delete_from_database(self, table_name, name):
        with sqlite3.connect(self.database_name) as conn:
            column = self._name_column(conn, table_name)
            if column is not None:
                conn.execute(
                    f'DELETE FROM "{table_name}" WHERE "{column}" = ?', (name,)
                )
