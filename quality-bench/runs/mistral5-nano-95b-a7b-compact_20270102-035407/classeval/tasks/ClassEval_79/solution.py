class SQLGenerator:
    def __init__(self, table_name):
        self.table_name = table_name

    @staticmethod
    def _value(value):
        if isinstance(value, str):
            return "'" + value.replace("'", "''") + "'"
        if value is None:
            return 'NULL'
        return str(value)

    def select(self, fields=None, condition=None):
        fields = '*' if fields is None else (', '.join(fields) if isinstance(fields, (list, tuple)) else fields)
        query = f'SELECT {fields} FROM {self.table_name}'
        if condition:
            query += f' WHERE {condition}'
        return query

    def insert(self, data):
        columns = ', '.join(data)
        values = ', '.join(self._value(value) for value in data.values())
        return f'INSERT INTO {self.table_name} ({columns}) VALUES ({values})'

    def update(self, data, condition):
        assignments = ', '.join(f'{key} = {self._value(value)}' for key, value in data.items())
        query = f'UPDATE {self.table_name} SET {assignments}'
        if condition:
            query += f' WHERE {condition}'
        return query

    def delete(self, condition):
        query = f'DELETE FROM {self.table_name}'
        if condition:
            query += f' WHERE {condition}'
        return query

    def select_female_under_age(self, age):
        return self.select(condition=f"sex = 'female' AND age < {age}")

    def select_by_age_range(self, min_age, max_age):
        return self.select(condition=f'age BETWEEN {min_age} AND {max_age}')
