import math
from decimal import Decimal

from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError

from app import db
from app.models import Category, Product
from app.models import Category, Order, Product, order_items

products_bp = Blueprint("products", __name__)

@products_bp.route("/products", methods=["GET"])
def list_products():
    products = Product.query.order_by(Product.product_id).all()
    return jsonify([p.to_dict() for p in products]), 200


@products_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product.to_dict()), 200

def validate_product(data, partial=False):
    """Mengembalikan (data_bersih, pesan_error). Kalau valid, pesan_error = None."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object"

    clean = {}

    if "name" in data or not partial:
        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            return None, "name is required and must be a non-empty string"
        if len(name.strip()) > 150:
            return None, "name must be at most 150 characters"
        clean["name"] = name.strip()

    if "price" in data or not partial:
        price = data.get("price")
        if (
            isinstance(price, bool)
            or not isinstance(price, (int, float))
            or not math.isfinite(price)
            or price <= 0
            or price >= 10**8
        ):
            return None, "price is required and must be a number greater than 0"
        clean["price"] = Decimal(str(price))

    if "stock" in data:
        stock = data["stock"]
        if isinstance(stock, bool) or not isinstance(stock, int) or stock < 0:
            return None, "stock must be an integer greater than or equal to 0"
        clean["stock"] = stock
    elif not partial:
        clean["stock"] = 0

    if "category_id" in data or not partial:
        category_id = data.get("category_id")
        if isinstance(category_id, bool) or not isinstance(category_id, int):
            return None, "category_id is required and must be an integer"
        if db.session.get(Category, category_id) is None:
            return None, "category_id does not exist"
        clean["category_id"] = category_id

    return clean, None

@products_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)
    clean, error = validate_product(data)
    if error:
        return jsonify({"error": error}), 400

    product = Product(**clean)
    try:
        db.session.add(product)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify(product.to_dict()), 201

@products_bp.route("/products/<int:product_id>", methods=["PUT"])
def update_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json(silent=True)
    clean, error = validate_product(data, partial=True)
    if error:
        return jsonify({"error": error}), 400
    if not clean:
        return jsonify({"error": "No valid fields to update"}), 400

    for field, value in clean.items():
        setattr(product, field, value)

    try:
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify(product.to_dict()), 200

INACTIVE_STATUSES = ("completed", "cancelled")


@products_bp.route("/products/<int:product_id>", methods=["DELETE"])
def delete_product(product_id):
    product = db.session.get(Product, product_id)
    if product is None:
        return jsonify({"error": "Product not found"}), 404

    try:
        statuses = db.session.execute(
            db.select(Order.status)
            .join(order_items, order_items.c.order_id == Order.order_id)
            .where(order_items.c.product_id == product_id)
        ).scalars().all()

        if any(status not in INACTIVE_STATUSES for status in statuses):
            return jsonify({"error": "Product cannot be deleted because it is in active orders"}), 409
        if statuses:
            return jsonify({"error": "Product cannot be deleted because it appears in past orders"}), 409

        db.session.delete(product)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify({"message": "Product deleted"}), 200