from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from config import Config

app = Flask(__name__)
app.config.from_object(Config)

db = SQLAlchemy(app)
migrate = Migrate(app, db)

# Diimpor di bawah supaya tidak terjadi circular import
from app import models  # noqa: E402,F401
from app.routes.auth import auth_bp  # noqa: E402
from app.routes.users import users_bp  # noqa: E402
from app.routes.products import products_bp  # noqa: E402
from app.routes.categories import categories_bp  # noqa: E402
from app.routes.orders import orders_bp  # noqa: E402

app.register_blueprint(users_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(products_bp)
app.register_blueprint(categories_bp)
app.register_blueprint(orders_bp)
