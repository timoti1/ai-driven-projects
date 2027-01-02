class SQLGenerator:
    """Generates simple SQL statements for one table."""

    def __init__(self, table_name):
        self.table_name = table_name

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

    def _fields(self, fields):
        if fields is None:
            return '*'
        if isinstance(fields, (list, tuple, set)):
            return ', '.join(str(field) for field in fields)
        return str(fields)

    def select(self, fields=None, condition=None):
        """Build a SELECT statement for this table."""
        query = 'SELECT %s FROM %s' % (self._fields(fields), self.table_name)
        if condition:
            query += ' WHERE %s' % condition
        return query

    def insert(self, data):
        """Build an INSERT statement out of a dict of column/value pairs."""
        columns = ', '.join(str(key) for key in data.keys())
        values = ', '.join(self._value(value) for value in data.values())
        return 'INSERT INTO %s (%s) VALUES (%s)' % (self.table_name, columns, values)

    def update(self, data, condition):
        """Build an UPDATE statement out of a dict of column/value pairs."""
        assignments = ', '.join(
            '%s = %s' % (key, self._value(value)) for key, value in data.items()
        )
        query = 'UPDATE %s SET %s' % (self.table_name, assignments)
        if condition:
            query += ' WHERE %s' % condition
        return query

    def delete(self, condition):
        """Build a DELETE statement for this table."""
        query = 'DELETE FROM %s' % self.table_name
        if condition:
            query += ' WHERE %s' % condition
        return query

    def select_female_under_age(self, age):
        """Select all female rows younger than the given age."""
        return ("SELECT * FROM %s WHERE gender = 'female' AND age < %s"
                % (self.table_name, age))

    def select_by_age_range(self, min_age, max_age):
        """Select all rows whose age lies inside the given range (inclusive)."""
        return ('SELECT * FROM %s WHERE age BETWEEN %s AND %s'
                % (self.table_name, min_age, max_age))
