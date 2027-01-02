
import sqlite3
class DatabaseProcessor:
    def __init__(self, database_name):
        self.database_name = database_name
        self.connection = sqlite3.connect(self.database_name)
    def _conn(self):
        return sqlite3.connect(self.database_name)
    def create_table(self, table_name, key1, key2):
        conn=self._conn(); cur=conn.cursor()
        cur.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (id INTEGER PRIMARY KEY, {key1} TEXT, {key2} INTEGER)")
        conn.commit(); conn.close()
    def insert_into_database(self, table_name, data):
        conn=self._conn(); cur=conn.cursor()
        cols=[k for k in data[0].keys()] if data else []
        for row in data:
            vals=[row.get(c) for c in cols]
            placeholders=",".join("?" for _ in cols)
            cur.execute(f"INSERT INTO {table_name} ({','.join(cols)}) VALUES ({placeholders})", vals)
        conn.commit(); conn.close()
    def search_database(self, table_name, name):
        conn=self._conn(); cur=conn.cursor()
        try:
            cur.execute(f"SELECT * FROM {table_name} WHERE name=?", (name,))
            rows=cur.fetchall()
        except Exception:
            # try second column generic: find column named name else first text col
            cur.execute(f"SELECT * FROM {table_name}")
            rows=[r for r in cur.fetchall() if name in r]
        conn.close()
        return rows if rows else None
    def delete_from_database(self, table_name, name):
        conn=self._conn(); cur=conn.cursor()
        try: cur.execute(f"DELETE FROM {table_name} WHERE name=?", (name,))
        except Exception: pass
        conn.commit(); conn.close()
