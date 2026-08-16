import sqlite3

def check():
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()
    
    cur.execute("SELECT COUNT(*) FROM personnel")
    total_personnel = cur.fetchone()[0]
    
    cur.execute("SELECT COUNT(*) FROM personnel WHERE is_stub = 1")
    stub_personnel = cur.fetchone()[0]

    cur.execute("SELECT role, COUNT(*) FROM personnel GROUP BY role")
    roles = cur.fetchall()

    print(f"Total personnel: {total_personnel}")
    print(f"Total stubs created: {stub_personnel}")
    print("Role breakdown:")
    for r in roles:
        print(f"  {r[0]}: {r[1]}")

    cur.execute("PRAGMA foreign_key_check(teams)")
    team_violations = cur.fetchall()
    print(f"Foreign key violations in teams: {len(team_violations)}")

    cur.execute("PRAGMA foreign_key_check(project_user)")
    pu_violations = cur.fetchall()
    print(f"Foreign key violations in project_user: {len(pu_violations)}")

check()
