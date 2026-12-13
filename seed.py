from app import app
from models import db, Category, Product

PH = "images/placeholder.svg"  # временная картинка

CATALOG = {
    "Смартфоны": [
        {"title": "Смартфон Xiaomi 18 Pro", "price": 649990, "image": "images/Iphone.png", "stock": 12,
         "description": "Флагманский смартфон с мощным процессором, ярким экраном и камерой на 200 Мп.",
         "specs": "Экран: 6.4 дюйма, 2436×1120, до 120 Гц\n"
                  "Процессор: Snapdragon 8 Elite Gen 6\n"
                  "Память: 12 ГБ / 256 или 512 ГБ\n"
                  "Аккумулятор: 6000 мА·ч, зарядка 90 Вт\n"
                  "Камера: 200 Мп (оптика Leica)\n"
                  "Защита: IP68"},
        {"title": "Смартфон Samsung Galaxy S24", "price": 499990, "image": "images/samsung_s24.jpg", "stock": 8,
         "description": "Компактный флагман с ярким экраном и хорошей камерой.", "specs": ""},
        {"title": "Смартфон Apple iPhone 15", "price": 549990, "image": "images/iphone 15.jpg", "stock": 10,
         "description": "Смартфон Apple с USB-C и отличной камерой.", "specs": ""},
    ],
    "Ноутбуки": [
        {"title": "Ноутбук Samsung Book2 Pro 360", "price": 804222, "image": "images/noyt.png", "stock": 5,
         "description": "Ноутбук-трансформер с сенсорным экраном для работы и учёбы.", "specs": ""},
        {"title": "Ноутбук Apple MacBook Air 13", "price": 699990, "image": "images/macbook_air.png", "stock": 6,
         "description": "Тонкий и лёгкий ноутбук с долгой работой от батареи.", "specs": ""},
        {"title": "Ноутбук Lenovo IdeaPad 3", "price": 289990, "image": "images/lenovo_IdeaPad 3.avif", "stock": 15,
         "description": "Недорогой ноутбук для учёбы и повседневных задач.", "specs": ""},
    ],
    "Наушники": [
        {"title": "Наушники Apple AirPods 3", "price": 99990, "image": "images/naushniki.png", "stock": 20,
         "description": "Беспроводные наушники с зарядным чехлом.", "specs": ""},
        {"title": "Наушники Sony WH-1000XM5", "price": 169990, "image": "images/sony-wh1000xm.png", "stock": 7,
         "description": "Полноразмерные наушники с шумоподавлением.", "specs": ""},
    ],
    "Часы": [
        {"title": "Смарт-часы Huawei Watch Fit 5", "price": 84990, "image": "images/chasi.png", "stock": 14,
         "description": "Смарт-часы для спорта и повседневной жизни.", "specs": ""},
        {"title": "Смарт-часы Apple Watch Series 9", "price": 219990, "image": "images/watch-s9.png", "stock": 9,
         "description": "Умные часы с яркой подсветкой и датчиками здоровья.", "specs": ""},
    ],
    "Планшеты": [
        {"title": "Планшет Apple iPad Air", "price": 349990, "image": "images/ipad_air.png", "stock": 6,
         "description": "Лёгкий планшет для работы, учёбы и развлечений.", "specs": ""},
    ],
    "Аксессуары": [
        {"title": "Клавиатура Logitech MX Keys", "price": 59990, "image": "images/mx-keys.png", "stock": 18,
         "description": "Беспроводная клавиатура с удобными клавишами и подсветкой.", "specs": ""},
    ],
}

with app.app_context():
    db.drop_all()      # стираем старые таблицы, чтобы скрипт можно было запускать повторно
    db.create_all()

    for cat_name, items in CATALOG.items():
        category = Category(name=cat_name)
        db.session.add(category)
        for it in items:
            db.session.add(Product(
                title=it["title"],
                description=it["description"],
                specs=it["specs"],
                price=it["price"],
                image_url=it["image"],
                stock=it["stock"],
                category=category,
            ))

    db.session.commit()
    print(f"Категорий: {Category.query.count()}, товаров: {Product.query.count()}")