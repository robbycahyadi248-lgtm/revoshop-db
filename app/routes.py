from flask import jsonify, request
from werkzeug.security import generate_password_hash

from app import app, db
from app.models import User

products = [
    {"id": 1, "name": "Kaos Polos", "price": 75000},
    {"id": 2, "name": "Topi", "price": 50000},
    {"id": 3, "name": "Jaket Hoodie", "price": 250000},
]


@app.route("/products")
def list_products():
    return jsonify(products)


@app.route("/products/<int:product_id>")
def get_product(product_id):
    for p in products:
        if p["id"] == product_id:
            return jsonify(p)
    return jsonify({"error": "Product not found"}), 404


def user_to_dict(user):
    # password_hash sengaja tidak dikembalikan
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email or not password:
        return jsonify({"error": "username, email, and password are required"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(
        username=username,
        email=email,
        password_hash=generate_password_hash(password),
    )
    db.session.add(user)
    db.session.commit()
    return jsonify(user_to_dict(user)), 201


@app.route("/users/<int:user_id>")
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user_to_dict(user)), 200


@app.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404

    data = request.get_json(silent=True) or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not username or not email:
        return jsonify({"error": "username and email are required"}), 400

    # Email boleh sama dengan miliknya sendiri, tapi tidak boleh milik user lain
    existing = User.query.filter_by(email=email).first()
    if existing and existing.id != user.id:
        return jsonify({"error": "Email already registered"}), 409

    user.username = username
    user.email = email
    if password:
        user.password_hash = generate_password_hash(password)

    db.session.commit()
    return jsonify(user_to_dict(user)), 200

@app.route("/users/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404

    # User yang sudah punya order tidak boleh dihapus (menjaga relasi orders)
    if user.orders:
        return jsonify({"error": "User has orders and cannot be deleted"}), 409

    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted"}), 200