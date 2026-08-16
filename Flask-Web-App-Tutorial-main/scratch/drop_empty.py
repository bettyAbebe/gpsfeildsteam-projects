import sqlite3

conn = sqlite3.connect(r"c:\Users\hp\Documents\bethel\Flask-Web-App-Tutorial-main\Flask-Web-App-Tutorial-main\database.db")
c = conn.cursor()

tables_to_drop = [
    'qualitative_enumerators_deprecated',
    'quantitative_enumerators_deprecated',
    'supervisors_deprecated',
    'coordinators_deprecated'
]

for table in tables_to_drop:
    try:
        c.execute(f"DROP TABLE {table}")
        print(f"Dropped {table}")
    except Exception as e:
        print(f"Failed to drop {table}: {e}")
        
conn.commit()
conn.close()
