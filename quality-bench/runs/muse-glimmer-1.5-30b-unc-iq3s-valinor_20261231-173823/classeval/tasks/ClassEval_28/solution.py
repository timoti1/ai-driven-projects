import sqlite3, pandas as pd
class DatabaseProcessor:
    def __init__(self, database_name): self.database_name=database_name
    def create_table(self, table_name, key1, key2):
        conn=sqlite3.connect(self.database_name)
        conn.execute(f"CREATE TABLE IF NOT EXISTS {table_name} (id INTEGER PRIMARY KEY, {key1} TEXT, {key2} INTEGER)")
        conn.commit(); conn.close()
    def insert_into_database(self, table_name, data):
        conn=sqlite3.connect(self.database_name); cur=conn.cursor()
        cols=[c[1] for c in cur.execute(f"PRAGMA table_info({table_name})").fetchall() if c[1]!='id']
        for row in data:
            cur.execute(f"INSERT INTO {table_name} ({cols[0]}, {cols[1]}) VALUES (?,?)", (row[cols[0]], row[cols[1]]))
        conn.commit(); conn.close()
    def search_database(self, table_name, name):
        conn=sqlite3.connect(self.database_name); cur=conn.cursor()
        rows=cur.execute(f"SELECT * FROM {table_name} WHERE {cur.execute(f'PRAGMA table_info({table_name})').fetchall()[1][1]}=?", (name,)).fetchall(); conn.close()
        return rows if rows else None
    def delete_from_database(self, table_name, name):
        conn=sqlite3.connect(self.database_name); cur=conn.cursor()
        info=cur.execute(f"PRAGMA table_info({table_name})").fetchall(); key=info[1][1]
        cur.execute(f"DELETE FROM {table_name} WHERE {key}=?", (name,)); conn.commit(); conn.close()
