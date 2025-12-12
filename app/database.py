from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine, Engine
from sqlalchemy.orm import sessionmaker, Session

from .models import Base


class Database:
    """SQLAlchemy database connection manager."""

    def __init__(self, dsn: str) -> None:
        self.dsn = dsn
        # Ensure psycopg (v3) driver is used
        if dsn.startswith("postgresql://") and "+psycopg" not in dsn:
            dsn = dsn.replace("postgresql://", "postgresql+psycopg://")
        self.engine: Engine = create_engine(dsn, pool_pre_ping=True)
        self.SessionLocal = sessionmaker(
            autocommit=False, autoflush=False, bind=self.engine
        )

    def create_tables(self) -> None:
        """Create all tables defined in models."""
        Base.metadata.create_all(bind=self.engine)

    @contextmanager
    def session(self) -> Iterator[Session]:
        """Context manager for database session."""
        db_session = self.SessionLocal()
        try:
            yield db_session
            db_session.commit()
        except Exception:
            db_session.rollback()
            raise
        finally:
            db_session.close()

    def close(self) -> None:
        """Close database engine."""
        self.engine.dispose()


