from datetime import datetime

from app import db

def _num(value):
    """Numeric/Decimal -> float supaya aman untuk jsonify()."""
    return float(value) if value is not None else None

def _dt(value):
    return value.isoformat() if value else None 

def _num(value):    # mengubah Decimal (tipe kolom Numeric) jadi angka biasa supaya bisa jadi JSON
    return float(value) if value is not None else None

# Association table many-to-many orders <-> products (sesuai ERD)
order_items = db.Table(
    "order_items",
    db.Column("order_item_id", db.Integer, primary_key=True),
    db.Column("order_id", db.Integer, db.ForeignKey("orders.order_id"), nullable=False),
    db.Column("product_id", db.Integer, db.ForeignKey("products.product_id"), nullable=False),
    db.Column("quantity", db.Integer, nullable=False, default=1),
    db.Column("unit_price", db.Numeric(10, 2), nullable=False),
)


class User(db.Model):
    __tablename__ = "users"

    # Nama atribut mengikuti brief (id, username); kolom di DB tetap user_id dan name
    id = db.Column("user_id", db.Integer, primary_key=True)
    username = db.Column("name", db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    role = db.Column(db.String(20), nullable=False, server_default="customer")
    orders = db.relationship("Order", back_populates="user")

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": _dt(self.created_at),
        }
class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    products = db.relationship("Product", back_populates="category")

    def to_dict(self, include_products=False):
        data = {
            "category_id": self.category_id,
            "name": self.name,
            "created_at": _dt(self.created_at),
        }
        if include_products:
            data["products"] = [p.to_dict() for p in self.products]
        return data

class Product(db.Model):
    __tablename__ = "products"

    product_id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.category_id"), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    category = db.relationship("Category", back_populates="products")
    orders = db.relationship("Order", secondary=order_items, back_populates="products")

    def to_dict(self):
        return {
            "product_id": self.product_id,
            "category_id": self.category_id,
            "name": self.name,
            "price": _num(self.price),
            "stock": self.stock,
            "created_at": _dt(self.created_at),
        }


class Order(db.Model):
    __tablename__ = "orders"

    order_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.user_id"), nullable=False)
    order_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), nullable=False, default="pending")

    user = db.relationship("User", back_populates="orders")
    products = db.relationship("Product", secondary=order_items, back_populates="orders")