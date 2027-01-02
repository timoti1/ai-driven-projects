class SQLQueryBuilder:

    @staticmethod
    def select(table, columns='*', where=None):
        """Generate a SELECT statement."""
        sql = 'SELECT %s FROM %s' % (columns, table)
        if where:
            sql += ' WHERE %s' % where
        return sql

    @staticmethod
    def insert(table, data):
        """Generate an INSERT statement. data is a dict of column: value."""
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        return 'INSERT INTO %s (%s) VALUES (%s)' % (table, columns, placeholders)

    @staticmethod
    def delete(table, where=None):
        """Generate a DELETE statement."""
        sql = 'DELETE FROM %s' % table
        if where:
            sql += ' WHERE %s' % where
        return sql

    @staticmethod
    def update(table, data, where=None):
        """Generate an UPDATE statement. data is a dict of column: value."""
        set_clause = ', '.join('%s = %%s' % key for key in data.keys())
        sql = 'UPDATE %s SET %s' % (table, set_clause)
        if where:
            sql += ' WHERE %s' % where
        return sql