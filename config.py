import os


class Config:
    # Format: postgresql://user:password@host:port/dbname
    # Nilai asli disimpan di file .env (jangan di-commit)
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "postgresql://postgres:Robby2001$@localhost:5432/revoshop_db",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False