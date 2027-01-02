
class SQLQueryBuilder:
    @staticmethod
    def select(table, columns='*', where=None):
        sql=f"SELECT {columns} FROM {table}"
        if where: sql+=f" WHERE {where}"
        return sql+";"
    @staticmethod
    def insert(table, data):
        cols=','.join(data.keys()); vals=','.join(repr(v) for v in data.values())
        return f"INSERT INTO {table} ({cols}) VALUES ({vals});"
    @staticmethod
    def delete(table, where=None):
        return f"DELETE FROM {table}"+(f" WHERE {where};" if where else ";")
    @staticmethod
    def update(table, data, where=None):
        sets=', '.join(f"{k}={repr(v)}" for k,v in data.items())
        sql=f"UPDATE {table} SET {sets}"
        if where: sql+=f" WHERE {where}"
        return sql+";"
