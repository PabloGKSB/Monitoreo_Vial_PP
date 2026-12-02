from scripts.check_job_retries_postgres import check_store
from src.database import database_engine


def test_retry_migration_capacity_and_concurrency_on_disposable_sqlite(tmp_path):
    engine=database_engine(f'sqlite:///{tmp_path / "migration.db"}',test_backend=True)
    try:
        result=check_store(engine)
        assert result['migration_preserves_completed_duplicates']
        assert result['oldest_completed_is_canonical']
        assert result['migration_requires_drained_jobs']
        assert result['global_capacity_race_serialized']
    finally:
        engine.dispose()
