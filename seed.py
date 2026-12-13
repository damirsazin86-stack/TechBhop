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
         "description": "Компактный флагман с ярким экраном и хорошей камерой.", "specs": "Экран: 6.2 дюйма, 1080×2340\n"
          "Процессор: Snapdragon 8 Gen 3 (в части регионов Exynos 2400)\n"
          "Память: 8 ГБ / 128 или 256 ГБ\n"
          "Аккумулятор: 4000 мА·ч, зарядка 25 Вт\n"
          "Камера: основная 50 Мп\n"
          "Вес: 167 г"},
        {"title": "Смартфон Apple iPhone 15", "price": 549990, "image": "images/iphone 15.jpg", "stock": 10,
         "description": "Смартфон Apple с USB-C и отличной камерой.", "specs": "Экран: 6.1 дюйма OLED, 2556×1179\n"
         "Процессор: A16 Bionic\n"
         "Память: 128, 256 или 512 ГБ\n"
         "Камера: основная 48 Мп и сверхширокая 12 Мп\n"
         "Защита: IP68\n"
         "Разъём: USB-C"}
    ],
    "Ноутбуки": [
        {"title": "Ноутбук Samsung Book2 Pro 360", "price": 804222, "image": "images/noyt.png", "stock": 5,
         "description": "Ноутбук-трансформер с сенсорным экраном для работы и учёбы.", "specs": "Экран: 13.3 или 15.6 дюйма, Super AMOLED, Full HD (1920×1080)\n"
         "Процессор: Intel Core i5 или i7 (12 поколение)\n"
         "Память: 8, 16 или 32 ГБ LPDDR5, SSD от 256 ГБ до 1 ТБ\n"
         "Аккумулятор: 63 Вт·ч (13.3 дюйма) или 68 Вт·ч (15.6 дюйма)\n"
         "Порты: Thunderbolt 4, 2 × USB-C, microSD\n"
         "Особенность: экран складывается на 360°, поддержка S Pen"},
        {"title": "Ноутбук Apple MacBook Air 13", "price": 699990, "image": "images/macbook_air.png", "stock": 6,
         "description": "Тонкий и лёгкий ноутбук с долгой работой от батареи.", "specs": "Экран: 13.6 дюйма, 2560×1664\n"
         "Процессор: Apple M4 (10 ядер)\n"
         "Память: 16 ГБ (до 32 ГБ)\n"
         "Аккумулятор: до 18 часов\n"
         "Порты: 2 × Thunderbolt 4, MagSafe\n"
         "Вес: 1.24 кг"},
        {"title": "Ноутбук Lenovo IdeaPad 3", "price": 289990, "image": "images/lenovo_IdeaPad 3.avif", "stock": 15,
         "description": "Недорогой ноутбук для учёбы и повседневных задач.", "specs": "Экран: 15.6 дюйма, Full HD (1920×1080)\n"
         "Процессор: AMD Ryzen или Intel Core (зависит от версии)\n"
         "Накопитель: SSD M.2 до 1 ТБ\n"
         "Аккумулятор: 35–45 Вт·ч (зависит от версии)"},
    ],
    "Наушники": [
        {"title": "Наушники Apple AirPods 3", "price": 99990, "image": "images/naushniki.png", "stock": 20,
         "description": "Беспроводные наушники с зарядным чехлом.", "specs": "Чип: Apple H1\n"
         "Звук: пространственное аудио с отслеживанием головы\n"
         "Защита: IPX4 (пот и вода)\n"
         "Зарядка чехла: MagSafe, Qi или Lightning\n"
         "Активное шумоподавление: нет"},
        {"title": "Наушники Sony WH-1000XM5", "price": 169990, "image": "images/sony-wh1000xm.png", "stock": 7,
         "description": "Полноразмерные наушники с шумоподавлением.", "specs": "Тип: полноразмерные закрытые, Bluetooth 5.2\n"
         "Динамики: 30 мм\n"
         "Шумоподавление: активное, Auto NC Optimizer\n"
         "Время работы: до 30 ч с шумоподавлением, до 40 ч без него\n"
         "Кодеки: SBC, AAC, LDAC\n"
         "Вес: около 250 г"},
    ],
    "Часы": [
        {"title": "Смарт-часы Huawei Watch Fit 5", "price": 84990, "image": "images/chasi.png", "stock": 14,
         "description": "Смарт-часы для спорта и повседневной жизни.", "specs": "Экран: 1.82 дюйма AMOLED, 480×408, до 2500 нит\n"
         "Автономность: до 10 дней (лёгкое использование), до 7 дней (обычное)\n"
         "Защита: 5 ATM\n"
         "Память: 64 ГБ\n"
         "Навигация: двухдиапазонный GPS\n"
         "Вес: около 27 г без ремешка"},
        {"title": "Смарт-часы Apple Watch Series 9", "price": 219990, "image": "images/watch-s9.png", "stock": 9,
         "description": "Умные часы с яркой подсветкой и датчиками здоровья.", "specs": "Экран: Always-On Retina LTPO OLED, до 2000 нит\n"
         "Размеры: 41 или 45 мм\n"
         "Чип: S9 SiP, память 64 ГБ\n"
         "Аккумулятор: до 18 часов (до 36 часов в режиме энергосбережения)\n"
         "Защита: водонепроницаемость до 50 м\n"
         "Управление: жест Double Tap"},
    ],
    "Планшеты": [
        {"title": "Планшет Apple iPad Air", "price": 349990, "image": "images/ipad_air.png", "stock": 6,
         "description": "Лёгкий планшет для работы, учёбы и развлечений.", "specs": "Экран: 11 дюймов Liquid Retina, 2360×1640, 500 нит\n"
         "Процессор: Apple M4 (8 ядер), 12 ГБ памяти\n"
         "Накопитель: от 128 ГБ до 1 ТБ\n"
         "Камера: основная 12 Мп, фронтальная 12 Мп (Center Stage)\n"
         "Аккумулятор: до 10 часов\n"
         "Связь: Wi-Fi 7, Bluetooth 6\n"
         "Вес: 464 г"},
    ],
    "Аксессуары": [
        {"title": "Клавиатура Logitech MX Keys", "price": 59990, "image": "images/mx-keys.png", "stock": 18,
         "description": "Беспроводная клавиатура с удобными клавишами и подсветкой.","specs": "Тип: беспроводная полноразмерная, с цифровым блоком\n"
         "Подключение: Bluetooth или USB-приёмник Logi Bolt, до 3 устройств\n"
         "Подсветка: умная, включается при приближении рук\n"
         "Аккумулятор: USB-C, до 10 дней, до 5 месяцев без подсветки\n"
         "Вес: 810 г"},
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