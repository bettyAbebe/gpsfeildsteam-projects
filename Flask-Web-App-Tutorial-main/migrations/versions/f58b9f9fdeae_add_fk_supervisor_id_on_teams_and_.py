"""add_fk_supervisor_id_on_teams_and_project_user

Revision ID: f58b9f9fdeae
Revises: 
Create Date: 2026-08-16 00:20:15.847417

This migration:
1. Creates unified personnel table
2. Backfills data from 4 legacy tables
3. Creates stubs for orphans (3 supervisors, 131 enumerators)
4. Recreates projects with PK
5. Recreates teams and project_user with proper FKs to personnel and projects
"""
from alembic import op
import sqlalchemy as sa


revision = 'f58b9f9fdeae'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    conn = op.get_bind()

    # --- Cleanup: drop any leftover temp tables from failed attempts or auto-creation ---
    for tmp in ['supervisors_new', 'projects_new', 'teams_new', 'project_user_new', 'personnel']:
        conn.execute(sa.text(f"DROP TABLE IF EXISTS [{tmp}]"))

    # 1. Create unified personnel table
    conn.execute(sa.text("""
        CREATE TABLE personnel (
            gps_id TEXT PRIMARY KEY NOT NULL,
            role TEXT NOT NULL,
            is_stub BOOLEAN DEFAULT 0,
            timestamp TEXT, firstName TEXT, middleName TEXT, lastName TEXT,
            sex TEXT, age TEXT, phone_main TEXT, phone_other TEXT,
            email TEXT, tin TEXT, region TEXT, zone TEXT, woreda TEXT,
            city TEXT, language TEXT, qualification TEXT, position TEXT,
            years_experience TEXT, software_experience TEXT,
            gps_experience TEXT, gps_experience_project_years TEXT,
            consultacy_experience TEXT, research_area TEXT
        )
    """))

    # 2. Backfill from existing tables (deduplicating with MIN(rowid))
    # Supervisors
    conn.execute(sa.text("""
        INSERT INTO personnel (gps_id, role, is_stub, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, gps_experience, gps_experience_project_years, consultacy_experience, research_area)
        SELECT gps_id, 'supervisor', 0, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, gps_experience, gps_experience_project_years, consultacy_experience, research_area
        FROM supervisors WHERE rowid IN (SELECT MIN(rowid) FROM supervisors GROUP BY gps_id)
    """))
    # Coordinators
    conn.execute(sa.text("""
        INSERT INTO personnel (gps_id, role, is_stub, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, gps_experience, gps_experience_project_years, consultacy_experience, research_area)
        SELECT gps_id, 'coordinator', 0, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, gps_experience, gps_experience_project_years, consultacy_experience, research_area
        FROM coordinators WHERE rowid IN (SELECT MIN(rowid) FROM coordinators GROUP BY gps_id)
        ON CONFLICT(gps_id) DO NOTHING
    """))
    # Quantitative Enumerators
    conn.execute(sa.text("""
        INSERT INTO personnel (gps_id, role, is_stub, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, software_experience, gps_experience, gps_experience_project_years)
        SELECT gps_id, 'quantitative_enumerator', 0, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, software_experience, gps_experience, gps_experience_project_years
        FROM quantitative_enumerators WHERE rowid IN (SELECT MIN(rowid) FROM quantitative_enumerators GROUP BY gps_id)
        ON CONFLICT(gps_id) DO NOTHING
    """))
    # Qualitative Enumerators
    conn.execute(sa.text("""
        INSERT INTO personnel (gps_id, role, is_stub, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, gps_experience, gps_experience_project_years)
        SELECT gps_id, 'qualitative_enumerator', 0, timestamp, firstName, middleName, lastName, sex, age, phone_main, phone_other, email, tin, region, zone, woreda, city, language, qualification, position, years_experience, gps_experience, gps_experience_project_years
        FROM qualitative_enumerators WHERE rowid IN (SELECT MIN(rowid) FROM qualitative_enumerators GROUP BY gps_id)
        ON CONFLICT(gps_id) DO NOTHING
    """))

    # 3. Create stubs for orphans
    # Supervisors (3)
    conn.execute(sa.text("""
        INSERT INTO personnel (gps_id, role, is_stub, firstName, lastName)
        SELECT DISTINCT supervisor_id, 'supervisor', 1, 'Unknown (migrated stub)', 'Unknown (migrated stub)'
        FROM teams
        WHERE supervisor_id NOT IN (SELECT gps_id FROM personnel)
          AND supervisor_id IS NOT NULL AND supervisor_id != ''
    """))
    # Enumerators (131)
    conn.execute(sa.text("""
        INSERT INTO personnel (gps_id, role, is_stub, firstName, lastName)
        SELECT DISTINCT enumerator_id, 'enumerator', 1, 'Unknown (migrated stub)', 'Unknown (migrated stub)'
        FROM teams
        WHERE enumerator_id NOT IN (SELECT gps_id FROM personnel)
          AND enumerator_id IS NOT NULL AND enumerator_id != ''
    """))

    # 4. Recreate projects with PK (deduplicating 12 IDs)
    conn.execute(sa.text("""
        CREATE TABLE projects_new (
            id INTEGER, project_id TEXT PRIMARY KEY NOT NULL,
            project_name TEXT, project_type TEXT, start_date TEXT, end_date TEXT,
            description TEXT, supervisors TEXT, enumerators TEXT, project_status TEXT
        )
    """))
    conn.execute(sa.text("""
        INSERT INTO projects_new SELECT id, project_id, project_name, project_type, start_date, end_date, description, supervisors, enumerators, project_status FROM projects WHERE rowid IN (SELECT MIN(rowid) FROM projects GROUP BY project_id)
    """))
    conn.execute(sa.text("DROP TABLE projects"))
    conn.execute(sa.text("ALTER TABLE projects_new RENAME TO projects"))

    # 5. Recreate teams with FKs to personnel and projects (deduplicating 365 composite keys)
    conn.execute(sa.text("""
        CREATE TABLE teams_new (
            id INTEGER UNIQUE, project_id TEXT NOT NULL, supervisor_id TEXT NOT NULL,
            supervisor_name TEXT, enumerator_id TEXT NOT NULL, enumerator_name TEXT, region TEXT,
            PRIMARY KEY (project_id, supervisor_id, enumerator_id),
            FOREIGN KEY (project_id) REFERENCES projects(project_id),
            FOREIGN KEY (supervisor_id) REFERENCES personnel(gps_id),
            FOREIGN KEY (enumerator_id) REFERENCES personnel(gps_id)
        )
    """))
    conn.execute(sa.text("""
        INSERT INTO teams_new SELECT id, project_id, supervisor_id, supervisor_name, enumerator_id, enumerator_name, region FROM teams WHERE rowid IN (SELECT MIN(rowid) FROM teams GROUP BY project_id, supervisor_id, enumerator_id)
    """))
    conn.execute(sa.text("DROP TABLE teams"))
    conn.execute(sa.text("ALTER TABLE teams_new RENAME TO teams"))

    # 6. Recreate project_user with FKs to personnel and projects
    conn.execute(sa.text("""
        CREATE TABLE project_user_new (
            id INTEGER UNIQUE, project_id TEXT NOT NULL, project_name TEXT,
            supervisor_id TEXT NOT NULL, supervisor_name TEXT, user_name TEXT,
            password TEXT, created_on TEXT, ex_date TEXT, status TEXT,
            PRIMARY KEY (project_id, supervisor_id),
            FOREIGN KEY (project_id) REFERENCES projects(project_id),
            FOREIGN KEY (supervisor_id) REFERENCES personnel(gps_id)
        )
    """))
    conn.execute(sa.text("""
        INSERT INTO project_user_new SELECT id, project_id, project_name, supervisor_id, supervisor_name, user_name, password, created_on, ex_date, status FROM project_user WHERE rowid IN (SELECT MIN(rowid) FROM project_user GROUP BY project_id, supervisor_id)
    """))
    conn.execute(sa.text("DROP TABLE project_user"))
    conn.execute(sa.text("ALTER TABLE project_user_new RENAME TO project_user"))


def downgrade():
    conn = op.get_bind()
    # Not implementing full downgrade for raw data transformations,
    # as we would need to reverse the personnel table back into 4 separate tables,
    # remove the stubs, etc. We will just leave it as is or raise NotImplementedError.
    raise NotImplementedError("Downgrade not implemented for this complex data migration.")
