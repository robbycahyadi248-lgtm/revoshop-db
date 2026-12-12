"""Menambah sample data many-to-many: satu order berisi beberapa produk.

    python seed_order_items.py
"""
from dotenv import load_dotenv

load_dotenv()  

from app import app, db  # noqa: E402
from app.models import Order, Product, User, order_items  # noqa: E402

with app.app_context():
    user = User.query.order_by(User.id).first()
    products = Product.query.order_by(Product.product_id).limit(3).all()

    if user is None or len(products) < 2:
        raise SystemExit("Butuh minimal 1 user dan 2 produk di database.")

    order = Order(user_id=user.id, status="pending")
    db.session.add(order)
    db.session.flush()  # supaya order_id sudah terisi

    for qty, product in enumerate(products, start=1):
        db.session.execute(
            order_items.insert().values(
                order_id=order.order_id,
                product_id=product.product_id,
                quantity=qty,
                unit_price=product.price,
            )
        )

    db.session.commit()
    print(f"Order {order.order_id} (user {user.id}) dihubungkan ke produk:")
    for p in products:
        print(f"  - {p.product_id}: {p.name}")