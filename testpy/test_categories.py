def make_category(client, name="Elektronik"):
    response = client.post("/categories", json={"name": name})
    assert response.status_code == 201
    return response.get_json()


# ---------- POST /categories ----------

def test_create_category_success(client):
    response = client.post("/categories", json={"name": "Elektronik"})
    data = response.get_json()

    assert response.status_code == 201
    assert data["name"] == "Elektronik"
    assert "category_id" in data


def test_create_category_missing_name(client):
    response = client.post("/categories", json={})

    assert response.status_code == 400
    assert "name" in response.get_json()["error"]


def test_create_category_duplicate_name(client):
    make_category(client, "Elektronik")
    response = client.post("/categories", json={"name": "Elektronik"})

    assert response.status_code == 409
    assert "already exists" in response.get_json()["error"]


# ---------- GET /categories ----------

def test_list_categories_returns_all(client):
    make_category(client, "Elektronik")
    make_category(client, "Buku")
    response = client.get("/categories")
    names = [c["name"] for c in response.get_json()]

    assert response.status_code == 200
    assert names == ["Elektronik", "Buku"]


def test_list_categories_empty(client):
    response = client.get("/categories")

    assert response.status_code == 200
    assert response.get_json() == []


# ---------- GET /categories/<id> ----------

def test_get_category_with_products(client):
    category = make_category(client, "Elektronik")
    client.post("/products", json={
        "name": "Mouse", "price": 50000, "stock": 5,
        "category_id": category["category_id"],
    })
    response = client.get(f"/categories/{category['category_id']}")
    data = response.get_json()

    assert response.status_code == 200
    assert data["name"] == "Elektronik"
    assert len(data["products"]) == 1
    assert data["products"][0]["name"] == "Mouse"


def test_get_category_not_found(client):
    response = client.get("/categories/99999")

    assert response.status_code == 404
    assert "not found" in response.get_json()["error"]


# ---------- PUT /categories/<id> ----------

def test_update_category_success(client):
    category = make_category(client, "Elektronik")
    response = client.put(f"/categories/{category['category_id']}", json={"name": "Gadget"})

    assert response.status_code == 200
    assert response.get_json()["name"] == "Gadget"
    check = client.get(f"/categories/{category['category_id']}")
    assert check.get_json()["name"] == "Gadget"


def test_update_category_not_found(client):
    response = client.put("/categories/99999", json={"name": "Gadget"})

    assert response.status_code == 404


def test_update_category_invalid_name(client):
    category = make_category(client)
    response = client.put(f"/categories/{category['category_id']}", json={"name": "   "})

    assert response.status_code == 400
    assert "name" in response.get_json()["error"]


def test_update_category_duplicate_name(client):
    make_category(client, "Elektronik")
    other = make_category(client, "Buku")
    response = client.put(f"/categories/{other['category_id']}", json={"name": "Elektronik"})

    assert response.status_code == 409
    assert "already exists" in response.get_json()["error"]


# ---------- DELETE /categories/<id> ----------

def test_delete_category_success(client):
    category = make_category(client)
    response = client.delete(f"/categories/{category['category_id']}")

    assert response.status_code == 200
    assert response.get_json()["message"] == "Category deleted"
    assert client.get(f"/categories/{category['category_id']}").status_code == 404


def test_delete_category_not_found(client):
    response = client.delete("/categories/99999")

    assert response.status_code == 404


def test_delete_category_with_products_is_blocked(client):
    category = make_category(client)
    client.post("/products", json={
        "name": "Mouse", "price": 50000, "stock": 5,
        "category_id": category["category_id"],
    })
    response = client.delete(f"/categories/{category['category_id']}")

    assert response.status_code == 409
    assert "products" in response.get_json()["error"]
    assert client.get(f"/categories/{category['category_id']}").status_code == 200