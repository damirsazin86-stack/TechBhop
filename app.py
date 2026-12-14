from flask import Flask, render_template, request, redirect, url_for, session

from models import db, Category, Product

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///techbhop.db"
app.config["SECRET_KEY"] = "techbhop-dev-key"  # ключ, которым подписывается сессия
db.init_app(app)

with app.app_context():
    db.create_all()


@app.template_filter("money")
def money(value):
    return f"{value:,}".replace(",", " ") + " ₸"


def get_cart():
    """Корзина из сессии: словарь {"id товара": количество}."""
    return session.get("cart", {})


def cart_items():
    """Список позиций корзины и итоговая сумма."""
    items = []
    total = 0
    for pid, qty in get_cart().items():
        product = db.session.get(Product, int(pid))
        if product is None:
            continue
        items.append({"product": product, "qty": qty})
        total += product.price * qty
    return items, total


@app.context_processor
def inject_cart_count():
    # переменная cart_count доступна во всех шаблонах (для шапки)
    return {"cart_count": sum(get_cart().values())}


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
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)


@app.post("/cart/add/<int:product_id>")
def cart_add(product_id):
    item = db.get_or_404(Product, product_id)
    cart = get_cart()
    key = str(item.id)
    if item.stock > 0:
        cart[key] = min(cart.get(key, 0) + 1, item.stock)  # не больше остатка
        session["cart"] = cart
    return redirect(request.referrer or url_for("catalog"))


@app.post("/cart/update/<int:product_id>")
def cart_update(product_id):
    item = db.get_or_404(Product, product_id)
    cart = get_cart()
    key = str(product_id)
    qty = request.form.get("qty", type=int)
    if key in cart and qty is not None:
        qty = min(qty, item.stock)
        if qty <= 0:
            cart.pop(key)
        else:
            cart[key] = qty
        session["cart"] = cart
    return redirect(url_for("cart"))


@app.post("/cart/remove/<int:product_id>")
def cart_remove(product_id):
    cart = get_cart()
    cart.pop(str(product_id), None)
    session["cart"] = cart
    return redirect(url_for("cart"))


if __name__ == "__main__":
    app.run(debug=True)