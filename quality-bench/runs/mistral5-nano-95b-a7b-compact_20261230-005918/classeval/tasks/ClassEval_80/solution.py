class SQLQueryBuilder:
    """Static SQL query construction helpers."""

    @staticmethod
    def _value(value):
        if isinstance(value, str):
            return "'" + value.replace("'", "''") + "'"
        if value is None:
            return "NULL"
        return str(value)

    @staticmethod
    def select(table, columns='*', where=None):
        if isinstance(columns, (list, tuple)):
            columns = ", ".join(columns)
        sql = f"SELECT {columns} FROM {table}"
        if where:
            sql += f" WHERE {where}"
        return sql

    @staticmethod
    def insert(table, data):
        columns = ", ".join(data.keys())
        values = ", ".join(SQLQueryBuilder._value(value) for value in data.values())
        return f"INSERT INTO {table} ({columns}) VALUES ({values})"

    @staticmethod
    def delete(table, where=None):
        sql = f"DELETE FROM {table}"
        if where:
            sql += f" WHERE {where}"
        return sql

    @staticmethod
    def update(table, data, where=None):
        assignments = ", ".join(f"{key} = {SQLQueryBuilder._value(value)}" for key, value in data.items())
        sql = f"UPDATE {table} SET {assignments}"
        if where:
            sql += f" WHERE {where}"
        return sql
