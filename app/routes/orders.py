from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import db
from app.models import Order, Product, User, order_items

orders_bp = Blueprint("orders", __name__)

ORDER_STATUSES = ("pending", "paid", "shipped", "completed", "cancelled")


def _is_int(value):
    return isinstance(value, int) and not isinstance(value, bool)


@orders_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    user_id = data.get("user_id")
    items = data.get("items")

    if not _is_int(user_id):
        return jsonify({"error": "user_id is required and must be an integer"}), 400
    if not isinstance(items, list) or not items:
        return jsonify({"error": "items is required and must be a non-empty list"}), 400

    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404

    lines = []  # pasangan (product, quantity)
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            return jsonify({"error": "Each item must be an object with product_id and quantity"}), 400

        product_id = item.get("product_id")
        quantity = item.get("quantity")
        if not _is_int(product_id) or not _is_int(quantity) or quantity <= 0:
            return jsonify({"error": "Each item needs an integer product_id and an integer quantity greater than 0"}), 400
        if product_id in seen:
            return jsonify({"error": f"Duplicate product_id {product_id} in items"}), 400
        seen.add(product_id)

        product = db.session.get(Product, product_id)
        if product is None:
            return jsonify({"error": f"Product {product_id} not found"}), 404
        lines.append((product, quantity))

    order = Order(user_id=user.id)
    try:
        db.session.add(order)
        db.session.flush()  # supaya order_id sudah terisi
        for product, quantity in lines:
            db.session.execute(
                order_items.insert().values(
                    order_id=order.order_id,
                    product_id=product.product_id,
                    quantity=quantity,
                    unit_price=product.price,
                )
            )
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify(order.to_dict(include_items=True)), 201

@orders_bp.route("/orders", methods=["GET"])
def list_orders():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify({"error": "user_id query parameter is required and must be an integer"}), 400
    if db.session.get(User, user_id) is None:
        return jsonify({"error": "User not found"}), 404

    orders = Order.query.filter_by(user_id=user_id).order_by(Order.order_id).all()
    return jsonify([o.to_dict() for o in orders]), 200


@orders_bp.route("/orders/<int:order_id>", methods=["GET"])
def get_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404
    return jsonify(order.to_dict(include_items=True)), 200

@orders_bp.route("/orders/<int:order_id>", methods=["PUT"])
def update_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    status = data.get("status")
    if not isinstance(status, str) or status not in ORDER_STATUSES:
        return jsonify({"error": "status is required and must be one of: " + ", ".join(ORDER_STATUSES)}), 400

    order.status = status
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Status was rejected by a database constraint"}), 400
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify(order.to_dict(include_items=True)), 200


@orders_bp.route("/orders/<int:order_id>", methods=["DELETE"])
def delete_order(order_id):
    order = db.session.get(Order, order_id)
    if order is None:
        return jsonify({"error": "Order not found"}), 404

    try:
        # Hapus item-itemnya dulu, baru ordernya
        db.session.execute(order_items.delete().where(order_items.c.order_id == order.order_id))
        db.session.delete(order)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify({"message": "Order deleted"}), 200