import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')
conn = sqlite3.connect('database.db')
cur = conn.cursor()
cur.execute("DELETE FROM supervisors WHERE firstName = '[STUB - orphan recovery]'")
print(f"Deleted {cur.rowcount} manual stubs.")
conn.commit()
conn.close()
