import os

# HARUS di atas "from app import ...": pakai SQLite di memori
# supaya database asli (revoshop_db) tidak tersentuh sama sekali.
os.environ["DATABASE_URL"] = "sqlite://"

import pytest  # noqa: E402

from app import app as flask_app  # noqa: E402
from app import db  # noqa: E402


@pytest.fixture
def client():
    flask_app.config["TESTING"] = True

    # Pengaman: jangan pernah menjalankan tes di database selain SQLite
    assert flask_app.config["SQLALCHEMY_DATABASE_URI"].startswith("sqlite"), \
        "Tes hanya boleh memakai SQLite, jangan database asli!"

    with flask_app.app_context():
        db.create_all()

    yield flask_app.test_client()

    with flask_app.app_context():
        db.session.remove()
        db.drop_all()