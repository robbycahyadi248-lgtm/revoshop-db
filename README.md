# RevoShop API

REST API untuk toko online RevoShop, dibangun dengan Flask, SQLAlchemy, dan PostgreSQL. Proyek ini menggabungkan database (Checkpoint 1), lapisan Flask + SQLAlchemy (Checkpoint 2), dan API lengkap (Checkpoint 3). Semuanya berjalan secara lokal.

## Fitur

- CRUD lengkap untuk **produk**, **kategori**, dan **order**.
- Registrasi user (password disimpan sebagai hash) dan login.
- Relasi many-to-many antara order dan produk lewat tabel `order_items`, yang menyimpan `quantity` dan `unit_price` (harga produk saat order dibuat).
- Validasi input dan penanganan error dengan `try/except`. Semua error memakai format `{"error": "pesan"}` dengan status code yang sesuai (400, 401, 404, 409, 500).
- Guard penghapusan: produk tidak bisa dihapus kalau masih ada di order, dan kategori tidak bisa dihapus kalau masih punya produk.
- Konfigurasi sensitif (URL database, secret key, mode debug) disimpan di file `.env`.

## Teknologi

Flask, Flask-SQLAlchemy, Flask-Migrate, PostgreSQL, pgAdmin, python-dotenv, dan Postman (pengujian manual).

## Tabel

| Tabel | Isi |
|---|---|
| `users` | Data akun pengguna |
| `categories` | Kategori produk |
| `products` | Produk, terhubung ke `categories` |
| `orders` | Pesanan, dibuat oleh `users` |
| `order_items` | Tabel penghubung `orders` dan `products` (many-to-many) |

## Prasyarat

- PostgreSQL 18 (service sedang berjalan)
- pgAdmin 4
- Python 3 (dikembangkan dengan Python 3.13)
- Password untuk user `postgres` sudah diatur saat instalasi

## Struktur Proyek

```
revoshop_db/
├── app/
│   ├── __init__.py          # membuat app, db, dan mendaftarkan blueprint
│   ├── models.py            # model User, Category, Product, Order, dan tabel order_items
│   └── routes/
│       ├── auth.py          # POST /auth/login
│       ├── categories.py
│       ├── orders.py
│       ├── products.py
│       └── users.py         # POST /users
├── DOCS/
│   ├── ERD.png              # diagram ERD
│   └── revoshop.postman_collection.json
├── migrations/              # riwayat migrasi Flask-Migrate
├── config.py                # membaca konfigurasi dari .env
├── schema.sql               # definisi tabel (Checkpoint 1)
├── seed.sql                 # data contoh
├── queries.sql              # contoh query (WHERE + ORDER BY + LIMIT)
├── seed_order_items.py      # sample data many-to-many
├── .env.example             # contoh isi .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Cara Menjalankan Secara Lokal

### 1. Siapkan database kosong

1. Buka pgAdmin 4, lalu connect ke server **PostgreSQL 18** dengan password user `postgres`.
2. Buat database: klik kanan **Databases** → **Create** → **Database...**, isi nama `revoshop_db`, lalu **Save**.

### 2. Siapkan proyek

1. Clone repositori dan masuk ke foldernya:
   ```
   git clone https://github.com/robbycahyadi248-lgtm/revoshop-db.git
   cd revoshop-db
   ```
2. Buat dan aktifkan virtual environment (Windows PowerShell):
   ```
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install dependensi:
   ```
   pip install -r requirements.txt
   ```
4. Salin `.env.example` menjadi `.env`, lalu isi nilainya (password PostgreSQL dan secret key):
   ```
   copy .env.example .env
   ```

### 3. Buat semua tabel lewat migrasi

```
flask --app app db upgrade
```

Cek di pgAdmin (klik kanan **Tables** → **Refresh**): harus ada lima tabel (`users`, `categories`, `products`, `orders`, `order_items`) ditambah `alembic_version`.

### 4. Isi data contoh (opsional)

1. Klik kanan `revoshop_db` → **Query Tool**.
2. Buka `seed.sql` (ikon folder), lalu jalankan **satu kali** dengan tombol **Execute (▶)**.
3. Sinkronkan penghitung id supaya `POST` tidak bentrok dengan data seed:
   ```sql
   SELECT setval(pg_get_serial_sequence('users', 'user_id'), COALESCE((SELECT MAX(user_id) FROM users), 1));
   SELECT setval(pg_get_serial_sequence('categories', 'category_id'), COALESCE((SELECT MAX(category_id) FROM categories), 1));
   SELECT setval(pg_get_serial_sequence('products', 'product_id'), COALESCE((SELECT MAX(product_id) FROM products), 1));
   SELECT setval(pg_get_serial_sequence('orders', 'order_id'), COALESCE((SELECT MAX(order_id) FROM orders), 1));
   SELECT setval(pg_get_serial_sequence('order_items', 'order_item_id'), COALESCE((SELECT MAX(order_item_id) FROM order_items), 1));
   ```
4. Cek hasilnya:
   ```sql
   SELECT * FROM products;
   ```
5. Buka `queries.sql` untuk mencoba contoh query (jalankan satu query per eksekusi).

> **Jangan** menjalankan `schema.sql` di database yang tabelnya sudah dibuat lewat migrasi.
> File itu diawali `DROP TABLE IF EXISTS`, jadi akan menghapus tabel beserta isinya dan membuatnya
> kembali menurut skema Checkpoint 1 (tanpa kolom `role` yang ditambahkan lewat migrasi).

### 5. Jalankan server

```
flask --app app run --debug
```

API tersedia di `http://127.0.0.1:5000`.

### Hanya database, tanpa API (Checkpoint 1)

Kalau hanya ingin mencoba skema dan query SQL: buat database `revoshop_db` (langkah 1), klik kanan `revoshop_db` → **Query Tool**, buka `schema.sql` lalu jalankan seluruh isinya (membuat 5 tabel), kemudian jalankan `seed.sql` satu kali. Menjalankan `schema.sql` ulang akan menghapus tabel lama beserta isinya, jadi jalankan `seed.sql` lagi sesudahnya.

## Endpoint

| Modul | Method | URL | Keterangan |
|---|---|---|---|
| User | POST | `/users` | Mendaftarkan user baru (username, email, password) |
| User | POST | `/auth/login` | Login dengan email dan password |
| Product | POST | `/products` | Membuat produk baru (name, price, stock, category_id) |
| Product | GET | `/products` | Daftar semua produk |
| Product | GET | `/products/<id>` | Satu produk |
| Product | PUT | `/products/<id>` | Mengubah produk (hanya field yang dikirim) |
| Product | DELETE | `/products/<id>` | Menghapus produk (ditolak kalau ada di order) |
| Category | POST | `/categories` | Membuat kategori |
| Category | GET | `/categories` | Daftar semua kategori |
| Category | GET | `/categories/<id>` | Satu kategori beserta produknya |
| Category | PUT | `/categories/<id>` | Mengubah nama kategori |
| Category | DELETE | `/categories/<id>` | Menghapus kategori (ditolak kalau masih punya produk) |
| Order | POST | `/orders` | Membuat order (user_id dan items) |
| Order | GET | `/orders?user_id=<id>` | Daftar order milik satu user |
| Order | GET | `/orders/<id>` | Satu order beserta item, detail produk, dan total |
| Order | PUT | `/orders/<id>` | Mengubah status order |
| Order | DELETE | `/orders/<id>` | Menghapus order beserta item-itemnya |

Contoh body `POST /orders`:

```json
{"user_id": 1, "items": [{"product_id": 2, "quantity": 2}, {"product_id": 3, "quantity": 1}]}
```

## Koleksi Postman

Seluruh request untuk semua endpoint (user, product, category, dan order) ada di
[`DOCS/revoshop.postman_collection.json`](DOCS/revoshop.postman_collection.json).

Cara memakainya: di Postman klik **Import**, pilih file tersebut, jalankan server
(`flask --app app run --debug`), lalu kirim request dari folder yang diinginkan.

## Aturan Bisnis dan Keputusan Desain

- **Login tanpa token.** Sesuai brief, "user yang sedang login" cukup diwakili `user_id` yang dikirim client pada `POST /orders` dan `GET /orders`. Login hanya memeriksa email dan password.
- **Atribut `User`.** Model memakai `id` dan `username`, yang dipetakan ke kolom `user_id` dan `name` dari skema Checkpoint 1, sehingga struktur tabel tidak berubah.
- **Harga di order.** `unit_price` diambil dari harga produk saat order dibuat, jadi perubahan harga produk di kemudian hari tidak mengubah order lama.
- **Stok tidak dikurangi** saat order dibuat (di luar cakupan brief).
- **Order aktif** adalah order dengan status selain `completed` dan `cancelled`. Produk yang ada di order aktif tidak bisa dihapus. Produk yang hanya pernah ada di order selesai atau batal juga ditahan (409) supaya riwayat order tidak rusak.
- **Status order** yang diterima: `pending`, `paid`, `shipped`, `completed`, `cancelled`.
- **`PUT /products/<id>`** memperbarui hanya field yang dikirim (update sebagian).
- **Menghapus order** ikut menghapus item-itemnya di `order_items`.

## ERD

![ERD](DOCS/ERD.png)

### Postman

[Download Postman Collection](DOCS/Revoshop API.postman_collection.json)

### pgAdmin

![Tabel di pgAdmin](DOCS/screenshots/pgadmin-tables.png)