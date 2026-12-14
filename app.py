from flask import Flask, render_template,request

from models import db, Category, Product

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///techbhop.db"
db.init_app(app)

with app.app_context():
    db.create_all()


@app.template_filter("money")
def money(value):
    return f"{value:,}".replace(",", " ") + " ₸"


@app.route("/")
def index():
    products = Product.query.order_by(Product.id).limit(4).all()
    return render_template("index.html", products=products)


@app.route("/catalog")
def catalog():
    category_id = request.args.get("category", type=int)
    q = request.args.get("q", "").strip()

    query = Product.query
    if category_id:
        query = query.filter_by(category_id=category_id)
    products = query.order_by(Product.id).all()

    if q:
        needle = q.casefold()
        products = [p for p in products if needle in p.title.casefold()]

    categories = Category.query.order_by(Category.name).all()
    return render_template(
        "catalog.html",
        products=products,
        categories=categories,
        current_category=category_id,
        q=q,
    )


@app.route("/product/<int:product_id>")
def product(product_id):
    item = db.get_or_404(Product, product_id)
    specs = []
    for line in (item.specs or "").splitlines():
        name, sep, value = line.partition(":")
        if sep:
            specs.append((name.strip(), value.strip()))
    return render_template("product.html", product=item, specs=specs)


@app.route("/cart")
def cart():
    # Пока корзина для примера, настоящая будет на сессиях
    first = db.session.get(Product, 1)
    third = db.session.get(Product, 3)
    items = [{"product": p, "qty": q} for p, q in ((first, 1), (third, 2)) if p]
    total = sum(it["product"].price * it["qty"] for it in items)
    return render_template("cart.html", items=items, total=total)


if __name__ == "__main__":
    app.run(debug=True)