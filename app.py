import os
import re
import uuid
from functools import wraps
from hmac import compare_digest

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, session, abort

from models import db, Category, Product, Order, OrderItem, User, ORDER_STATUSES

load_dotenv()

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///techbhop.db"
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-key-change-me")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # загрузки не больше 5 МБ
db.init_app(app)

ADMIN_USER = os.environ.get("ADMIN_USER", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")
UPLOAD_DIR = os.path.join(app.static_folder, "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
os.makedirs(UPLOAD_DIR, exist_ok=True)

with app.app_context():
    db.create_all()


@app.template_filter("money")
def money(value):
    return f"{value:,}".replace(",", " ") + " ₸"


# ---------- корзина ----------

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


def get_current_user():
    uid = session.get("user_id")
    return db.session.get(User, uid) if uid else None


@app.context_processor
def inject_globals():
    # переменные доступны во всех шаблонах
    return {
        "cart_count": sum(get_cart().values()),
        "is_admin": bool(session.get("is_admin")),
        "current_user": get_current_user(),
    }
# ---------- страницы магазина ----------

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
    user = get_current_user()
    form = {"name": user.name} if user else {}
    return render_template("cart.html", items=items, total=total, form=form, error=None)


@app.post("/cart/add/<int:product_id>")
def cart_add(product_id):
    item = db.get_or_404(Product, product_id)
    cart = get_cart()
    key = str(item.id)
    if item.stock > 0:
        cart[key] = min(cart.get(key, 0) + 1, item.stock)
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


# ---------- заказ ----------

@app.post("/order")
def order_create():
    items, total = cart_items()
    if not items:
        return redirect(url_for("cart"))

    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()
    address = request.form.get("address", "").strip()

    error = None
    if not (name and phone and address):
        error = "Заполните все поля формы."
    elif len(re.sub(r"\D", "", phone)) < 10:
        error = "Введите телефон полностью (не меньше 10 цифр)."
    else:
        for it in items:
            if it["qty"] > it["product"].stock:
                error = f"Товара «{it['product'].title}» осталось только {it['product'].stock} шт."
                break

    if error:
        return render_template("cart.html", items=items, total=total, form=request.form, error=error)

    user = get_current_user()
    order = Order(customer_name=name, phone=phone, address=address,
                  total_price=total, user_id=user.id if user else None)
    db.session.add(order)
    for it in items:
        product = it["product"]
        db.session.add(OrderItem(order=order, product_id=product.id,
                                 quantity=it["qty"], price=product.price))
        product.stock -= it["qty"]
    db.session.commit()

    session.pop("cart", None)
    session["last_order"] = order.id
    return redirect(url_for("order_done", order_id=order.id))


@app.route("/order/<int:order_id>")
def order_done(order_id):
    order = db.get_or_404(Order, order_id)
    user = get_current_user()
    is_owner = bool(user and order.user_id == user.id)
    if session.get("last_order") != order_id and not is_owner:
        abort(404)
    return render_template("order_done.html", order=order)

# ---------- аккаунты покупателей ----------

def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not get_current_user():
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


@app.route("/register", methods=["GET", "POST"])
def register():
    if get_current_user():
        return redirect(url_for("account_orders"))

    error = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        password2 = request.form.get("password2", "")

        if not (name and email and password):
            error = "Заполните все поля."
        elif not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
            error = "Введите корректный email."
        elif len(password) < 6:
            error = "Пароль должен быть не короче 6 символов."
        elif password != password2:
            error = "Пароли не совпадают."
        elif User.query.filter_by(email=email).first():
            error = "Аккаунт с таким email уже существует."
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            session["user_id"] = user.id
            return redirect(url_for("account_orders"))

    return render_template("register.html", error=error, form=request.form)


@app.route("/login", methods=["GET", "POST"])
def login():
    if get_current_user():
        return redirect(url_for("account_orders"))

    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session["user_id"] = user.id
            nxt = request.args.get("next", "")
            if nxt.startswith("/") and not nxt.startswith("//"):
                return redirect(nxt)
            return redirect(url_for("account_orders"))
        error = "Неверный email или пароль."

    return render_template("login.html", error=error)


@app.post("/logout")
def logout():
    session.pop("user_id", None)
    return redirect(url_for("index"))


@app.route("/account")
@login_required
def account_orders():
    user = get_current_user()
    orders = Order.query.filter_by(user_id=user.id).order_by(Order.created_at.desc()).all()
    return render_template("account_orders.html", orders=orders)
# ---------- админ-панель ----------

def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def save_image(file):
    """Сохраняет загруженное фото в static/uploads и возвращает путь для БД."""
    if not file or not file.filename:
        return None
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Допустимые форматы фото: png, jpg, jpeg, webp, gif.")
    name = f"{uuid.uuid4().hex}.{ext}"
    file.save(os.path.join(UPLOAD_DIR, name))
    return f"uploads/{name}"


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    error = None
    if request.method == "POST":
        user = request.form.get("username", "").encode()
        password = request.form.get("password", "").encode()
        if compare_digest(user, ADMIN_USER.encode()) and compare_digest(password, ADMIN_PASSWORD.encode()):
            session["is_admin"] = True
            nxt = request.args.get("next", "")
            return redirect(nxt if nxt.startswith("/admin") else url_for("admin_products"))
        error = "Неверный логин или пароль."
    return render_template("admin_login.html", error=error)

@app.post("/admin/products/<int:product_id>/delete")
@admin_required
def admin_product_delete(product_id):
    item = db.get_or_404(Product, product_id)

    if OrderItem.query.filter_by(product_id=item.id).first():
        products = Product.query.order_by(Product.id).all()
        error = (f"Товар «{item.title}» есть в оформленных заказах, поэтому его нельзя удалить. "
                 "Поставьте остаток 0, и он будет отображаться как «Нет в наличии».")
        return render_template("admin_products.html", products=products, error=error)

    # фото, загруженное через админку, удаляем с диска (картинки из static/images не трогаем)
    if item.image_url and item.image_url.startswith("uploads/"):
        try:
            os.remove(os.path.join(app.static_folder, item.image_url))
        except OSError:
            pass

    db.session.delete(item)
    db.session.commit()
    return redirect(url_for("admin_products"))

@app.post("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("index"))


@app.route("/admin")
@app.route("/admin/products")
@admin_required
def admin_products():
    products = Product.query.order_by(Product.id).all()
    return render_template("admin_products.html", products=products)


def product_form_view(product=None):
    categories = Category.query.order_by(Category.name).all()
    error = None
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        specs = request.form.get("specs", "").strip()
        price = request.form.get("price", type=int)
        stock = request.form.get("stock", type=int)
        category_id = request.form.get("category_id", type=int)

        if not title:
            error = "Введите название товара."
        elif price is None or price < 0:
            error = "Цена должна быть числом от 0."
        elif stock is None or stock < 0:
            error = "Остаток должен быть числом от 0."
        elif db.session.get(Category, category_id) is None:
            error = "Выберите категорию."
        else:
            try:
                image = save_image(request.files.get("image"))
            except ValueError as e:
                error = str(e)
            else:
                if product is None:
                    product = Product(image_url=image or "images/placeholder.svg")
                    db.session.add(product)
                elif image:
                    product.image_url = image
                product.title = title
                product.description = description
                product.specs = specs
                product.price = price
                product.stock = stock
                product.category_id = category_id
                db.session.commit()
                return redirect(url_for("admin_products"))

    return render_template("admin_product_form.html", product=product,
                           categories=categories, error=error, form=request.form)


@app.route("/admin/products/new", methods=["GET", "POST"])
@admin_required
def admin_product_new():
    return product_form_view()


@app.route("/admin/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def admin_product_edit(product_id):
    return product_form_view(db.get_or_404(Product, product_id))


@app.route("/admin/orders")
@admin_required
def admin_orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template("admin_orders.html", orders=orders, statuses=ORDER_STATUSES)


@app.post("/admin/orders/<int:order_id>/status")
@admin_required
def admin_order_status(order_id):
    order = db.get_or_404(Order, order_id)
    new_status = request.form.get("status")

    # отменённый заказ окончательный; другие статусы можно менять свободно
    if new_status in ORDER_STATUSES and order.status != "Отменён" and new_status != order.status:
        if new_status == "Отменён":
            for it in order.items:        # при отмене возвращаем товар на склад
                it.product.stock += it.quantity
        order.status = new_status
        db.session.commit()
    return redirect(url_for("admin_orders"))
# ---------- страницы ошибок ----------

@app.errorhandler(404)
def not_found(e):
    return render_template(
        "error.html", code=404, title="Страница не найдена",
        text="Такой страницы нет. Возможно, товар удалён или адрес введён с ошибкой."), 404


@app.errorhandler(413)
def too_large(e):
    return render_template(
        "error.html", code=413, title="Файл слишком большой",
        text="Фото не должно быть больше 5 МБ. Вернитесь назад и выберите файл поменьше."), 413


@app.errorhandler(500)
def server_error(e):
    return render_template(
        "error.html", code=500, title="Что-то пошло не так",
        text="На сервере произошла ошибка. Попробуйте позже."), 500
if __name__ == "__main__":
    app.run(debug=True)