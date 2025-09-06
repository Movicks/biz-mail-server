"""initial tables

Revision ID: 0001
Revises: 
Create Date: 2025-09-05

"""
from alembic import op
import sqlalchemy as sa
import enum

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


class companystatus(enum.Enum):
    active = 'active'
    suspended = 'suspended'

class userrole(enum.Enum):
    superadmin = 'superadmin'
    companyadmin = 'companyadmin'
    employee = 'employee'


def upgrade() -> None:
    # Create enums (PostgreSQL). For other DBs, SQLAlchemy will inline check constraints
    company_status = sa.Enum('active', 'suspended', name='companystatus')
    user_role = sa.Enum('superadmin', 'companyadmin', 'employee', name='userrole')
    company_status.create(op.get_bind(), checkfirst=True)
    user_role.create(op.get_bind(), checkfirst=True)

    op.create_table(
        'companies',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('name', sa.String(length=255), nullable=False, unique=True, index=True),
        sa.Column('domain_alias', sa.String(length=255), nullable=False, unique=True, index=True),
        sa.Column('status', company_status, nullable=False, server_default='active'),
        sa.Column('owner_user_id', sa.Integer(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('email', sa.String(length=255), nullable=False, unique=True, index=True),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('first_name', sa.String(length=100), nullable=False),
        sa.Column('last_name', sa.String(length=100), nullable=False),
        sa.Column('role', user_role, nullable=False),
        sa.Column('company_id', sa.Integer(), sa.ForeignKey('companies.id'), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )

    op.create_index('ix_companies_name', 'companies', ['name'], unique=True)
    op.create_index('ix_companies_domain_alias', 'companies', ['domain_alias'], unique=True)
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_role', 'users', ['role'], unique=False)


def downgrade() -> None:
    op.drop_index('ix_users_role', table_name='users')
    op.drop_index('ix_users_email', table_name='users')
    op.drop_table('users')

    op.drop_index('ix_companies_domain_alias', table_name='companies')
    op.drop_index('ix_companies_name', table_name='companies')
    op.drop_table('companies')

    user_role = sa.Enum(name='userrole')
    company_status = sa.Enum(name='companystatus')
    user_role.drop(op.get_bind(), checkfirst=True)
    company_status.drop(op.get_bind(), checkfirst=True)