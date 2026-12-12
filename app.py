from flask import Flask, render_template

app = Flask(__name__)

CATEGORIES = ["Смартфоны", "Ноутбуки", "Наушники", "Часы"]

PRODUCTS = [
    {"id": 1, "title": "Смартфон Xiaomi 18 Pro", "price": 649990,
     "image": "images/Iphone.png", "category": "Смартфоны"},
    {"id": 2, "title": "Ноутбук Samsung Book2 Pro 360", "price": 804222,
     "image": "images/noyt.png", "category": "Ноутбуки"},
    {"id": 3, "title": "Наушники Apple AirPods 3", "price": 99990,
     "image": "images/naushniki.png", "category": "Наушники"},
    {"id": 4, "title": "Смарт-часы Huawei Watch Fit 5", "price": 84990,
     "image": "images/chasi.png", "category": "Часы"},
]


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/catalog")
def catalog():
    return render_template("catalog.html", products=PRODUCTS, categories=CATEGORIES)


if __name__ == "__main__":
    app.run(debug=True)