from flask import Blueprint, jsonify, request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app import db
from app.models import Category

categories_bp = Blueprint("categories", __name__)


def validate_category(data):
    """Mengembalikan (nama_bersih, pesan_error). Kalau valid, pesan_error = None."""
    if not isinstance(data, dict):
        return None, "Request body must be a JSON object"

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return None, "name is required and must be a non-empty string"

    name = name.strip()
    if len(name) > 100:
        return None, "name must be at most 100 characters"

    return name, None

@categories_bp.route("/categories", methods=["POST"])
def create_category():
    name, error = validate_category(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400
    if Category.query.filter_by(name=name).first():
        return jsonify({"error": "Category name already exists"}), 409

    category = Category(name=name)
    try:
        db.session.add(category)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category name already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify(category.to_dict()), 201


@categories_bp.route("/categories", methods=["GET"])
def list_categories():
    categories = Category.query.order_by(Category.category_id).all()
    return jsonify([c.to_dict() for c in categories]), 200


@categories_bp.route("/categories/<int:category_id>", methods=["GET"])
def get_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404
    return jsonify(category.to_dict(include_products=True)), 200

@categories_bp.route("/categories/<int:category_id>", methods=["PUT"])
def update_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    name, error = validate_category(request.get_json(silent=True))
    if error:
        return jsonify({"error": error}), 400

    existing = Category.query.filter_by(name=name).first()
    if existing and existing.category_id != category.category_id:
        return jsonify({"error": "Category name already exists"}), 409

    category.name = name
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category name already exists"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify(category.to_dict()), 200


@categories_bp.route("/categories/<int:category_id>", methods=["DELETE"])
def delete_category(category_id):
    category = db.session.get(Category, category_id)
    if category is None:
        return jsonify({"error": "Category not found"}), 404

    # Kategori yang masih punya produk tidak boleh dihapus
    if category.products:
        return jsonify({"error": "Category cannot be deleted because it still has products"}), 409

    try:
        db.session.delete(category)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database error"}), 500

    return jsonify({"message": "Category deleted"}), 200