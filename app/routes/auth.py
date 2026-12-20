from sqlalchemy.exc import SQLAlchemyError
from app import db
from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash
from app.models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email")
    password = data.get("password")

    if not (isinstance(email, str) and email.strip() and isinstance(password, str) and password):
        return jsonify({"error": "email and password are required"}), 400

    try:
        user = User.query.filter_by(email=email.strip().lower()).first()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password"}), 401

    return jsonify({"message": "Login successful", "user": user.to_dict()}), 200

   