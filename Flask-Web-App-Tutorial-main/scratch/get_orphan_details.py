import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('database.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Get 3 orphaned supervisor IDs and their counts
print("=== 3 Orphaned Supervisor IDs ===")
cur.execute("""
    SELECT t.supervisor_id, COUNT(*) as affected_rows
    FROM teams t
    LEFT JOIN supervisors s ON t.supervisor_id = s.gps_id
    WHERE s.gps_id IS NULL AND t.supervisor_id IS NOT NULL AND t.supervisor_id != ''
    GROUP BY t.supervisor_id
    ORDER BY affected_rows DESC
""")
sup_orphans = cur.fetchall()
for row in sup_orphans:
    print(f"ID: {row['supervisor_id']}, Affected Rows: {row['affected_rows']}")

# Get 131 orphaned enumerator IDs and their counts
print("\n=== 131 Orphaned Enumerator IDs ===")
cur.execute("""
    SELECT t.enumerator_id, COUNT(*) as affected_rows
    FROM teams t
    LEFT JOIN qualitative_enumerators ql ON t.enumerator_id = ql.gps_id
    LEFT JOIN quantitative_enumerators qn ON t.enumerator_id = qn.gps_id
    WHERE ql.gps_id IS NULL AND qn.gps_id IS NULL AND t.enumerator_id IS NOT NULL AND t.enumerator_id != ''
    GROUP BY t.enumerator_id
    ORDER BY affected_rows DESC, t.enumerator_id ASC
""")
enum_orphans = cur.fetchall()
for row in enum_orphans:
    print(f"ID: {row['enumerator_id']}, Affected Rows: {row['affected_rows']}")

conn.close()
