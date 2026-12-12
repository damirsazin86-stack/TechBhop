from flask import Flask, render_template, abort

app = Flask(__name__)
from models import db, Category, Product, Order, OrderItem

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///techbhop.db"
db.init_app(app)

with app.app_context():
    db.create_all()

CATEGORIES = ["Смартфоны", "Ноутбуки", "Наушники", "Часы"]

PRODUCTS = [
    {"id": 1, "title": "Смартфон Xiaomi 18 Pro", "price": 649990,
     "image": "images/Iphone.png", "category": "Смартфоны",
     "description": "Флагманский смартфон с мощным процессором, ярким экраном и камерой на 200 Мп.",
     "specs": [
         ("Экран", "6.4 дюйма, 2436×1120, до 120 Гц"),
         ("Процессор", "Snapdragon 8 Elite Gen 6"),
         ("Память", "12 ГБ / 256 или 512 ГБ"),
         ("Аккумулятор", "6000 мА·ч, зарядка 90 Вт"),
         ("Камера", "200 Мп (оптика Leica)"),
         ("Защита", "IP68"),
     ]},
    {"id": 2, "title": "Ноутбук Samsung Book2 Pro 360", "price": 804222,
     "image": "images/noyt.png", "category": "Ноутбуки",
     "description": "Ноутбук-трансформер с сенсорным экраном для работы и учёбы.",
     "specs": []},
    {"id": 3, "title": "Наушники Apple AirPods 3", "price": 99990,
     "image": "images/naushniki.png", "category": "Наушники",
     "description": "Беспроводные наушники с зарядным чехлом.",
     "specs": []},
    {"id": 4, "title": "Смарт-часы Huawei Watch Fit 5", "price": 84990,
     "image": "images/chasi.png", "category": "Часы",
     "description": "Смарт-часы для спорта и повседневной жизни.",
     "specs": []},
]


@app.template_filter("money")
def money(value):
    return f"{value:,}".replace(",", " ") + " ₸"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/catalog")
def catalog():
    return render_template("catalog.html", products=PRODUCTS, categories=CATEGORIES)


@app.route("/product/<int:product_id>")
def product(product_id):
    item = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if item is None:
        abort(404)
    return render_template("product.html", product=item)

@app.route("/cart")
def cart():
  
    items = [
        {"product": PRODUCTS[0], "qty": 1},
        {"product": PRODUCTS[2], "qty": 2},
    ]
    total = sum(it["product"]["price"] * it["qty"] for it in items)
    return render_template("cart.html", items=items, total=total)
if __name__ == "__main__":
    app.run(debug=True)