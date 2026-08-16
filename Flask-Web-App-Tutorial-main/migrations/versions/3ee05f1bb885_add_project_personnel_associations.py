"""add project personnel associations

Revision ID: 3ee05f1bb885
Revises: c9628a3aa2cc
Create Date: 2026-08-16 01:44:59.060736

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '3ee05f1bb885'
down_revision = 'c9628a3aa2cc'
branch_labels = None
depends_on = None





def upgrade():
    # 1. Create the association tables IF NOT EXISTS
    connection = op.get_bind()
    
    connection.execute(sa.text('''
    CREATE TABLE IF NOT EXISTS project_supervisors (
        project_id VARCHAR(150) NOT NULL, 
        supervisor_id VARCHAR(150) NOT NULL, 
        PRIMARY KEY (project_id, supervisor_id), 
        FOREIGN KEY(project_id) REFERENCES projects (project_id), 
        FOREIGN KEY(supervisor_id) REFERENCES personnel (gps_id)
    )
    '''))
    
    connection.execute(sa.text('''
    CREATE TABLE IF NOT EXISTS project_enumerators (
        project_id VARCHAR(150) NOT NULL, 
        enumerator_id VARCHAR(150) NOT NULL, 
        PRIMARY KEY (project_id, enumerator_id), 
        FOREIGN KEY(project_id) REFERENCES projects (project_id), 
        FOREIGN KEY(enumerator_id) REFERENCES personnel (gps_id)
    )
    '''))

    # 2. Extract, parse, and insert data
    projects = connection.execute(sa.text("SELECT project_id, supervisors, enumerators FROM projects")).fetchall()
    
    import ast
    
    project_supervisors_data = []
    project_enumerators_data = []
    
    existing_personnel = set([row[0] for row in connection.execute(sa.text("SELECT gps_id FROM personnel")).fetchall()])
    new_stubs = []
    
    for project_id, supervisors_str, enumerators_str in projects:
        # Parse supervisors
        if supervisors_str:
            try:
                if '[' in supervisors_str:
                    sup_list = ast.literal_eval(supervisors_str)
                else:
                    sup_list = [x.strip().strip("'").strip('"') for x in supervisors_str.split(",")]
                    
                for s_id in sup_list:
                    if s_id and s_id not in existing_personnel:
                        new_stubs.append((s_id, 'supervisor', 'Unknown (migrated stub)'))
                        existing_personnel.add(s_id)
                    if s_id:
                        project_supervisors_data.append((project_id, s_id))
            except Exception as e:
                print(f"Failed to parse supervisors for project {project_id}: {supervisors_str}, error: {e}")
                
        # Parse enumerators
        if enumerators_str:
            try:
                if '[' in enumerators_str:
                    enum_list = ast.literal_eval(enumerators_str)
                else:
                    enum_list = [x.strip().strip("'").strip('"') for x in enumerators_str.split(",")]
                    
                for e_id in enum_list:
                    if e_id and e_id not in existing_personnel:
                        new_stubs.append((e_id, 'quantitative_enumerator', 'Unknown (migrated stub)'))
                        existing_personnel.add(e_id)
                    if e_id:
                        project_enumerators_data.append((project_id, e_id))
            except Exception as e:
                print(f"Failed to parse enumerators for project {project_id}: {enumerators_str}, error: {e}")

    # Insert stubs
    for stub in new_stubs:
        connection.execute(sa.text("INSERT INTO personnel (gps_id, role, firstName) VALUES (:gps_id, :role, :name)"), 
            {"gps_id": stub[0], "role": stub[1], "name": stub[2]})
            
    # Insert mappings
    for ps in project_supervisors_data:
        connection.execute(sa.text("INSERT OR IGNORE INTO project_supervisors (project_id, supervisor_id) VALUES (:project_id, :supervisor_id)"),
            {"project_id": ps[0], "supervisor_id": ps[1]})
            
    for pe in project_enumerators_data:
        connection.execute(sa.text("INSERT OR IGNORE INTO project_enumerators (project_id, enumerator_id) VALUES (:project_id, :enumerator_id)"),
            {"project_id": pe[0], "enumerator_id": pe[1]})
            
    # 3. NOT dropping columns due to SQLite foreign key constraints
    # We will leave `supervisors` and `enumerators` columns as deprecated


def downgrade():
    op.drop_table('project_enumerators')
    op.drop_table('project_supervisors')
