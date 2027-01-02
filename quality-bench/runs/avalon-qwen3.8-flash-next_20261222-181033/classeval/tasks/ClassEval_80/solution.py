class SQLQueryBuilder:
    """Builds simple SQL statements from their parts."""

    @staticmethod
    def _value(value):
        """Format a single python value as an SQL literal."""
        if isinstance(value, str):
            return "'" + value + "'"
        if value is None:
            return 'NULL'
        if isinstance(value, bool):
            return 'TRUE' if value else 'FALSE'
        return str(value)

    @staticmethod
    def _columns(columns):
        if isinstance(columns, (list, tuple, set)):
            return ', '.join(str(column) for column in columns)
        return str(columns)

    @staticmethod
    def select(table, columns='*', where=None):
        """Build a SELECT statement."""
        query = 'SELECT %s FROM %s' % (SQLQueryBuilder._columns(columns), table)
        if where:
            query += ' WHERE %s' % where
        return query

    @staticmethod
    def insert(table, data):
        """Build an INSERT statement out of a dict of column/value pairs."""
        columns = ', '.join(str(key) for key in data.keys())
        values = ', '.join(SQLQueryBuilder._value(value) for value in data.values())
        return 'INSERT INTO %s (%s) VALUES (%s)' % (table, columns, values)

    @staticmethod
    def delete(table, where=None):
        """Build a DELETE statement."""
        query = 'DELETE FROM %s' % table
        if where:
            query += ' WHERE %s' % where
        return query

    @staticmethod
    def update(table, data, where=None):
        """Build an UPDATE statement out of a dict of column/value pairs."""
        assignments = ', '.join(
            '%s = %s' % (key, SQLQueryBuilder._value(value)) for key, value in data.items()
        )
        query = 'UPDATE %s SET %s' % (table, assignments)
        if where:
            query += ' WHERE %s' % where
        return query
