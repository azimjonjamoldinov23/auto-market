# AUTO MARKET — Midnight Premium E-Commerce (Django Only)

**AUTO MARKET** — avtomobil ehtiyot qismlari va aksessuarlari uchun tijoriy, yagona monolit Django internet-do‘koni.

- **Arxitektura:** Faqat Django (Monolit) — Node.js, npm, React, Next.js va Vite ishlatilmagan.
- **Yagona server:** `http://127.0.0.1:8000/`
- **Admin panel:** `http://127.0.0.1:8000/admin/`
- **Dizayn:** Midnight Premium (`#0B0D10`, `#141820`, `#171B22`, `#2675F5`) — *"SIMPLE TO USE. PREMIUM TO LOOK."*

---

## 1. Loyiha strukturasi

```text
AUTO-MARKET/
├── manage.py
├── requirements.txt
├── .env / .env.example
├── README.md
├── config/
│   ├── settings.py          # DJANGO_ENV=dev|prod tanlagich
│   ├── settings_base.py     # Umumiy sozlamalar
│   ├── settings_dev.py      # Lokal ishlab chiqish (127.0.0.1)
│   ├── settings_prod.py     # Production xavfsizlik sozlamalari
│   ├── urls.py              # Barcha marshrutlar + sitemap.xml
│   ├── wsgi.py / asgi.py
├── apps/
│   ├── accounts/            # Custom User, register, login, logout, profil
│   ├── catalog/             # Category, Brand, CarModel, Product, seed_products, Excel I/O
│   ├── cart/                # Guest session cart + DB cart + login merge
│   ├── orders/              # DeliveryRegion, Order, OrderItem, checkout
│   ├── reviews/             # Sharhlar va avtomatik reyting hisoblash
│   ├── favorites/           # Sevimlilar (user + mehmon session)
│   ├── coupons/             # Chegirma kuponlari (foiz / aniq summa)
│   └── core/                # SiteSettings, ContactInfo, Banner, FAQ, SEO, sahifalar
├── templates/               # Barcha Django HTML5 shablonlari + Midnight Admin skin
├── static/                  # CSS design system, animatsiyalar, JS, SVG logo va favicon
├── media/                   # Hero banner, kategoriya va 108 ta mahsulot WebP rasmlari
├── scripts/
│   └── prepare_media.py     # WebP rasm tayyorlash va optimallashtirish skripti
└── tests/
    └── test_automarket.py   # Django avtomatlashtirilgan testlar to‘plami
```

---

## 2. O‘rnatish va ishga tushirish

```powershell
# 1. Loyiha papkasiga kiring
cd AUTO-MARKET

# 2. Virtual muhitni faollashtiring (yoki yangi yarating)
..\.venv\Scripts\Activate.ps1

# 3. Zarur kutubxonalarni o‘rnating (agar o‘rnatilmagan bo‘lsa)
pip install -r requirements.txt

# 4. .env faylini tekshiring (yoki .env.example dan nusxa oling)
copy .env.example .env

# 5. Migratsiyalarni qo‘llang
python manage.py migrate

# 6. 108 ta demo mahsulot va boshlang‘ich ma'lumotlarni yuklang (idempotent)
python manage.py seed_products

# 7. Admin (superuser) yarating
python manage.py createsuperuser

# 8. Yagona Django serverini ishga tushiring
python manage.py runserver 127.0.0.1:8000
```

Brauzerda oching:
- Sayt: http://127.0.0.1:8000/
- Admin panel: http://127.0.0.1:8000/admin/

> **Muhim:** `localhost` o‘rniga `127.0.0.1:8000` manzilidan foydalaning.

---

## 3. Demo ma'lumotlar va kuponlar

`python manage.py seed_products` buyrug‘i quyidagilarni xavfsiz (takrorlamasdan va admin qo‘shgan mahsulotlarni o‘chirmasdan) yaratadi:
- **12 ta kategoriya:** Dvigatel, Tormoz tizimi, Moy va filtrlar, Akkumulyatorlar, Shinalar, Disklar, Kuzov, Faralar, Salon aksessuarlari, Elektronika, Avtomobil parvarishi, Asbob-uskunalar.
- **20 ta brend** va **18 ta ommabop avtomobil modeli** (Cobalt, Gentra, Nexia 3, Malibu 2, Tracker 2, Onix, Kia K5, Camry, BYD Song Plus va b.).
- **108 ta demo mahsulot** (`is_demo=True`), har biri unikal SKU va alohida WebP rasmga ega.
- **14 ta yetkazib berish hududi** (O‘zbekiston bo‘ylab).
- **Kuponlar:** `AUTO10` (10% chegirma, min. 300 000 so‘m) va `WELCOME50K` (50 000 so‘m chegirma, min. 500 000 so‘m).

### Rasmlar haqida shaffoflik
- Hero banner va 6 ta kategoriya (`tormoz-tizimi`, `moy-va-filtrlar`, `shinalar`, `disklar`, `salon-aksessuarlari`, `elektronika`) **AI-generatsiya qilingan studio fotosuratlari** asosida tayyorlangan.
- Qolgan 6 ta kategoriya rasm generatsiya kvotasi tugaganligi sababli `scripts/prepare_media.py` orqali Midnight Premium uslubidagi studiya-yoritilgan WebP illyustratsiyalari bilan tayyorlandi.
- Har bir mahsulot (`108 ta`) unikal kadr, brend va SKU belgisi bilan alohida `media/products/<sku>.webp` faylga ega.

---

## 4. Admin panel va Excel Import / Export

Admin panelda:
- Mahsulot, kategoriya, brend, banner, narx, chegirma, ombor va buyurtma holatlarini boshqarish.
- **Excel/CSV Import & Export:** `/admin/catalog/product/` sahifasining yuqori o‘ng qismida «Excel/CSV Import» va «Excel (.xlsx) Export» tugmalari mavjud. (`openpyxl` o‘rnatilmagan bo‘lsa ham, o‘rnatilgan Python OOXML moduli orqali ishlaydi.)
- **Aloqa ma'lumotlari:** Telefon, Telegram, Instagram, Email va manzilni Admin → «Aloqa ma'lumotlari» bo‘limidan o‘zgartiring (soxta ma'lumotlar kiritilmagan).

---

## 5. Testlarni ishga tushirish

```powershell
python manage.py check
python manage.py test tests --verbosity=2
```

---

## 6. Production Deployment (PostgreSQL + Gunicorn + Nginx)

1. `.env` faylida production qiymatlarni o‘rnating:
   ```env
   DJANGO_ENV=prod
   DJANGO_DEBUG=False
   DJANGO_SECRET_KEY=<uzun-tasodifiy-xavfsiz-kalit>
   DJANGO_ALLOWED_HOSTS=yourdomain.uz,www.yourdomain.uz
   CSRF_TRUSTED_ORIGINS=https://yourdomain.uz
   DATABASE_URL=postgres://user:password@127.0.0.1:5432/automarket
   SITE_URL=https://yourdomain.uz
   ```
2. Statik fayllarni yig‘ing va migratsiyalarni bajaring:
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   ```
3. Gunicorn orqali ishga tushiring:
   ```bash
   gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
   ```
4. Nginx orqali `/static/` va `/media/` papkalarini xizmat qiling va TLS (HTTPS) yoqing.

### Ma'lumotlar bazasi zaxira nusxasi (Backup)
- **SQLite:** `copy db.sqlite3 backups\db_backup_YYYYMMDD.sqlite3`
- **PostgreSQL:** `pg_dump -Fc "$DATABASE_URL" > backups/automarket_$(date +%F).dump`
- Media papkasini muntazam zaxiralang: `media/`
