class SQLQueryBuilder:
    @staticmethod
    def select(table, columns='*', where=None):
        q=f"SELECT {columns} FROM {table}"
        if where: q+=f" WHERE {where}"
        return q
    @staticmethod
    def insert(table, data):
        cols=', '.join(data.keys()); vals=', '.join(f"'{v}'" if isinstance(v,str) else str(v) for v in data.values())
        return f"INSERT INTO {table} ({cols}) VALUES ({vals})"
    @staticmethod
    def delete(table, where=None):
        q=f"DELETE FROM {table}"
        if where: q+=f" WHERE {where}"
        return q
    @staticmethod
    def update(table, data, where=None):
        sets=', '.join(f"{k}='{v}'" if isinstance(v,str) else f"{k}={v}" for k,v in data.items())
        q=f"UPDATE {table} SET {sets}"
        if where: q+=f" WHERE {where}"
        return q
