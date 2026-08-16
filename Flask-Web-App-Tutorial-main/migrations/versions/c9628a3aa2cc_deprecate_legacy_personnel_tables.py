"""Deprecate legacy personnel tables

Revision ID: c9628a3aa2cc
Revises: f58b9f9fdeae
Create Date: 2026-08-16 01:22:44.247786

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'c9628a3aa2cc'
down_revision = 'f58b9f9fdeae'
branch_labels = None
depends_on = None


def upgrade():
    op.rename_table('qualitative_enumerators', 'qualitative_enumerators_deprecated')
    op.rename_table('quantitative_enumerators', 'quantitative_enumerators_deprecated')
    op.rename_table('supervisors', 'supervisors_deprecated')
    op.rename_table('coordinators', 'coordinators_deprecated')

def downgrade():
    op.rename_table('qualitative_enumerators_deprecated', 'qualitative_enumerators')
    op.rename_table('quantitative_enumerators_deprecated', 'quantitative_enumerators')
    op.rename_table('supervisors_deprecated', 'supervisors')
    op.rename_table('coordinators_deprecated', 'coordinators')
