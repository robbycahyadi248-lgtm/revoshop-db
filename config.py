import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SECRET_KEY = os.getenv("SECRET_KEY")
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    SQLALCHEMY_TRACK_MODIFICATIONS = False


if not Config.SQLALCHEMY_DATABASE_URI:
    raise RuntimeError(
        "DATABASE_URL belum diatur. Salin .env.example menjadi .env lalu isi nilainya."
    )