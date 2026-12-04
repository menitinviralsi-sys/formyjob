import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://tuntas:test-only@127.0.0.1:5432/tuntas_test",
)
os.environ.setdefault("APP_ENV", "test")
