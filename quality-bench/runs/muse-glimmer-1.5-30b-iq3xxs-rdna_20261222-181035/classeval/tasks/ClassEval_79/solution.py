
class SQLGenerator:
    def __init__(self, table_name): self.table_name=table_name
    def select(self, fields=None, condition=None):
        f=','.join(fields) if fields else '*'
        sql=f"SELECT {f} FROM {self.table_name}"
        if condition: sql+=f" WHERE {condition}"
        return sql+";"
    def insert(self, data):
        cols=','.join(data.keys()); vals=','.join(repr(v) for v in data.values())
        return f"INSERT INTO {self.table_name} ({cols}) VALUES ({vals});"
    def update(self, data, condition):
        sets=', '.join(f"{k}={repr(v)}" for k,v in data.items())
        return f"UPDATE {self.table_name} SET {sets} WHERE {condition};"
    def delete(self, condition): return f"DELETE FROM {self.table_name} WHERE {condition};"
    def select_female_under_age(self, age): return f"SELECT * FROM {self.table_name} WHERE gender='female' AND age < {age};"
    def select_by_age_range(self, min_age, max_age): return f"SELECT * FROM {self.table_name} WHERE age BETWEEN {min_age} AND {max_age};"
