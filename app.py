from flask import Flask, jsonify

app = Flask(__name__)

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