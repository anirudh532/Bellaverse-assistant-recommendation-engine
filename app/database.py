"""
SQLAlchemy engine/session setup + pgvector registration.
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from contextlib import contextmanager

from app.config import settings

engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True, future=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)

Base = declarative_base()


def init_pgvector_extension():
    """Ensure the pgvector extension is enabled. Call once at startup."""
    from sqlalchemy import text
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        conn.commit()


def create_all_tables():
    # Import models so they register on Base.metadata before create_all
    from app import models  # noqa: F401
    Base.metadata.create_all(bind=engine)
    run_lightweight_migrations()


# (table_name, column_name, column_ddl) - columns added to models.py AFTER
# a table may have already existed in someone's database. create_all() only
# creates missing TABLES; it never ALTERs existing ones, so a fresh column
# on an existing model needs an explicit entry here or old databases will
# throw UndefinedColumn errors on the next insert. This project intentionally
# skips a full migration tool (Alembic) for PoC simplicity - add a line here
# whenever you add a column to a model that might already be deployed.
_ADDITIVE_COLUMNS = [
    ("comments", "parent_comment_id", "VARCHAR REFERENCES comments(id)"),
]


def run_lightweight_migrations():
    """Best-effort, idempotent ALTER TABLE ... ADD COLUMN for columns in
    _ADDITIVE_COLUMNS that are missing from an already-existing table.
    Safe to call on every startup/seed run - a no-op once caught up."""
    from sqlalchemy import text, inspect

    inspector = inspect(engine)
    existing_tables = set(inspector.get_table_names())

    with engine.connect() as conn:
        for table, column, ddl in _ADDITIVE_COLUMNS:
            if table not in existing_tables:
                continue  # create_all() will have created it fresh, column included
            existing_columns = {c["name"] for c in inspector.get_columns(table)}
            if column in existing_columns:
                continue
            conn.execute(text(f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {column} {ddl}"))
            conn.commit()


def get_db():
    """FastAPI dependency: yields a DB session, closes it after the request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@contextmanager
def session_scope():
    """Context manager for use outside FastAPI (scripts, agents, seeding)."""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
