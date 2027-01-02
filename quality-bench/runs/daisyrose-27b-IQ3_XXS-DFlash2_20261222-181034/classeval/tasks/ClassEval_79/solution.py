class SQLGenerator:

    def __init__(self, table_name):
        self.table_name = table_name

    def select(self, fields=None, condition=None):
        pass

    def insert(self, data):
        pass

    def update(self, data, condition):
        pass

    def delete(self, condition):
        pass

    def select_female_under_age(self, age):
        pass

    def select_by_age_range(self, min_age, max_age):
        pass
