import os
from dataclasses import dataclass


@dataclass
class AppConfig:
    kurrentdb_uri: str = "esdb://localhost:2113?tls=false"
    postgres_dsn: str = "postgresql://cqrs:cqrs@localhost:5432/cqrs"
    projection_batch_size: int = 50
    persistence_module: str = "eventsourcing_kurrentdb.factory"

    @classmethod
    def from_env(cls) -> "AppConfig":
        return cls(
            kurrentdb_uri=os.getenv("KURRENTDB_URI", cls.kurrentdb_uri),
            postgres_dsn=os.getenv("POSTGRES_DSN", cls.postgres_dsn),
            projection_batch_size=int(
                os.getenv("PROJECTION_BATCH_SIZE", cls.projection_batch_size)
            ),
            persistence_module=os.getenv(
                "PERSISTENCE_MODULE", cls.persistence_module
            ),
        )

