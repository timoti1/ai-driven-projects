class SQLQueryBuilder:
    @staticmethod
    def _value(value):
        if isinstance(value, str):
            return "'" + value.replace("'", "''") + "'"
        if value is None:
            return 'NULL'
        return str(value)

    @staticmethod
    def select(table, columns='*', where=None):
        query = f'SELECT {columns} FROM {table}'
        if where:
            query += f' WHERE {where}'
        return query

    @staticmethod
    def insert(table, data):
        columns = ', '.join(data)
        values = ', '.join(SQLQueryBuilder._value(value) for value in data.values())
        return f'INSERT INTO {table} ({columns}) VALUES ({values})'

    @staticmethod
    def delete(table, where=None):
        query = f'DELETE FROM {table}'
        if where:
            query += f' WHERE {where}'
        return query

    @staticmethod
    def update(table, data, where=None):
        assignments = ', '.join(f'{key} = {SQLQueryBuilder._value(value)}' for key, value in data.items())
        query = f'UPDATE {table} SET {assignments}'
        if where:
            query += f' WHERE {where}'
        return query
