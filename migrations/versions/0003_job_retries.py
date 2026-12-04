"""Owner-scoped active-upload uniqueness and durable queue lookup."""
from alembic import op
import sqlalchemy as sa

revision = '0003_job_retries'
down_revision = '0002_backend_role'
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    schema = 'vial' if connection.dialect.name == 'postgresql' else None
    table = 'vial.jobs' if schema else 'jobs'
    # Stop writers and drain the old service before applying this revision.
    if connection.execute(sa.text(f"SELECT 1 FROM {table} WHERE status IN ('QUEUED','PROCESSING') LIMIT 1")).first():
        raise RuntimeError('Drain pending jobs before migration; no rows were changed')
    op.add_column('jobs', sa.Column('replay_canonical', sa.Boolean(), nullable=False,
                                  server_default=sa.true()), schema=schema)
    # Keep every historical ID, status, result, trip and original. Only the oldest
    # completed job represents a repeated upload; the rest remain accessible.
    connection.execute(sa.text(f"""WITH ranked AS (
        SELECT id, row_number() OVER (PARTITION BY owner_id, sha256 ORDER BY created_at, id) AS rank
        FROM {table} WHERE status <> 'FAILED')
        UPDATE {table} SET replay_canonical = false WHERE id IN (SELECT id FROM ranked WHERE rank > 1)"""))
    op.create_index('uq_jobs_owner_sha_active', 'jobs', ['owner_id', 'sha256'], unique=True,
                    schema=schema, postgresql_where=sa.text("status <> 'FAILED' AND replay_canonical = true"),
                    sqlite_where=sa.text("status <> 'FAILED' AND replay_canonical = true"))
    op.create_index('ix_jobs_queue', 'jobs', ['status', 'created_at', 'id'], schema=schema)


def downgrade():
    schema = 'vial' if op.get_bind().dialect.name == 'postgresql' else None
    op.drop_index('ix_jobs_queue', table_name='jobs', schema=schema)
    op.drop_index('uq_jobs_owner_sha_active', table_name='jobs', schema=schema)
    op.drop_column('jobs', 'replay_canonical', schema=schema)
