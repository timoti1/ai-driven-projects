class SQLGenerator:

    def __init__(self, table_name):
        self.table_name = table_name

    def select(self, fields=None, condition=None):
        """Generate a SELECT statement."""
        field_str = ', '.join(fields) if fields else '*'
        sql = 'SELECT %s FROM %s' % (field_str, self.table_name)
        if condition:
            sql += ' WHERE %s' % condition
        return sql

    def insert(self, data):
        """Generate an INSERT statement. data is a dict of column: value."""
        columns = ', '.join(data.keys())
        placeholders = ', '.join(['%s'] * len(data))
        return 'INSERT INTO %s (%s) VALUES (%s)' % (self.table_name, columns, placeholders)

    def update(self, data, condition):
        """Generate an UPDATE statement. data is a dict of column: value."""
        set_clause = ', '.join('%s = %%s' % key for key in data.keys())
        sql = 'UPDATE %s SET %s' % (self.table_name, set_clause)
        if condition:
            sql += ' WHERE %s' % condition
        return sql

    def delete(self, condition):
        """Generate a DELETE statement."""
        sql = 'DELETE FROM %s' % self.table_name
        if condition:
            sql += ' WHERE %s' % condition
        return sql

    def select_female_under_age(self, age):
        """Generate a SELECT for female characters under the given age."""
        return self.select(condition='gender = \'female\' AND age < %s' % age)

    def select_by_age_range(self, min_age, max_age):
        """Generate a SELECT for characters within an age range."""
        return self.select(condition='age >= %s AND age <= %s' % (min_age, max_age))