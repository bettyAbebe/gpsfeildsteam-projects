import sqlite3

conn = sqlite3.connect(r"c:\Users\hp\Documents\bethel\Flask-Web-App-Tutorial-main\Flask-Web-App-Tutorial-main\website\database.db")
c = conn.cursor()

c.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [row[0] for row in c.fetchall()]

for table in tables:
    if 'deprecated' in table:
        c.execute(f"SELECT COUNT(*) FROM {table}")
        count = c.fetchone()[0]
        print(f"Table {table} has {count} rows.")
        
conn.close()
