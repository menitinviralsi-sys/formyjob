from collections.abc import Iterator

from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Settings, get_settings


def create_database_engine(settings: Settings | None = None) -> Engine:
    resolved = settings or get_settings()
    pool_kwargs: dict[str, object] = {}
    connect_args: dict[str, object] = {}
    url = resolved.database_url
    if url.startswith("postgresql+psycopg://"):
        connect_args["connect_timeout"] = 2
    if resolved.app_env != "test":
        pool_kwargs.update(
            pool_size=resolved.database_pool_size,
            max_overflow=resolved.database_max_overflow,
            pool_timeout=resolved.database_pool_timeout,
        )
    return create_engine(
        url,
        echo=resolved.database_echo and resolved.app_env not in {"staging", "production"},
        pool_pre_ping=True,
        connect_args=connect_args,
        **pool_kwargs,
    )


engine = create_database_engine()
SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Iterator[Session]:
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


