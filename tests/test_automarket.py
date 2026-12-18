"""
Comprehensive Django test suite for AUTO MARKET e-commerce platform.
Covers: auth (register/login/logout), catalog/search/filter/sort, cart (guest & user),
coupons, checkout & backend price recalculation, stock checks, favorites, reviews,
admin permissions, Excel export/import, and idempotent seed_products.
"""
import io
from decimal import Decimal
from PIL import Image

from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client, TestCase
from django.urls import reverse

from apps.accounts.models import User
from apps.catalog.excel_io import export_products_xlsx, import_products_from_file
from apps.catalog.models import Brand, Category, Product
from apps.coupons.models import Coupon
from apps.favorites.models import Favorite
from apps.orders.models import DeliveryRegion, Order


def _make_test_image(name="test.png", color=(38, 117, 245)):
    buf = io.BytesIO()
    Image.new("RGB", (64, 64), color=color).save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile(name, buf.read(), content_type="image/png")


class AutoMarketTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_products", "--skip-images", stdout=io.StringIO())
        cls.customer = User.objects.create_user(
            username="mijoz",
            password="StrongPassword123!",
            first_name="Azimjon",
            phone="+998901234567",
        )
        cls.admin = User.objects.create_superuser(
            username="admin_am",
            email="admin@automarket.uz",
            password="AdminPassword123!",
        )
        cls.product = Product.objects.filter(is_active=True, stock__gte=5).first()
        cls.region = DeliveryRegion.objects.first()

    def test_seed_is_idempotent_and_has_over_100_products(self):
        initial_count = Product.objects.count()
        self.assertGreaterEqual(initial_count, 100)
        # Admin adds a custom product
        cat = Category.objects.first()
        brand = Brand.objects.first()
        custom = Product.objects.create(
            sku="ADMIN-CUSTOM-001",
            name="Admin maxsus mahsulot",
            category=cat,
            brand=brand,
            description="Maxsus tavsif",
            price=Decimal("150000"),
            stock=10,
            is_demo=False,
        )
        # Re-run seed command
        call_command("seed_products", "--skip-images", stdout=io.StringIO())
        self.assertEqual(Product.objects.count(), initial_count + 1)
        self.assertTrue(Product.objects.filter(pk=custom.pk).exists())

    def test_all_public_pages_return_200(self):
        urls = [
            reverse("core:home"),
            reverse("catalog:product_list"),
            reverse("catalog:category_list"),
            reverse("catalog:search") + "?q=Cobalt",
            self.product.get_absolute_url(),
            reverse("cart:detail"),
            reverse("accounts:login"),
            reverse("accounts:register"),
            reverse("accounts:favorites"),
            reverse("core:about"),
            reverse("core:contact"),
            reverse("core:faq"),
            reverse("core:delivery"),
            reverse("core:payment"),
            reverse("core:privacy"),
            reverse("core:terms"),
            reverse("core:robots_txt"),
            "/sitemap.xml",
        ]
        for url in urls:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Sahifa {url} xato qaytardi: {resp.status_code}")

    def test_404_page(self):
        resp = self.client.get("/bunday-sahifa-mavjud-emas/")
        self.assertEqual(resp.status_code, 404)

    def test_search_filter_and_sort(self):
        resp = self.client.get(reverse("catalog:search"), {"q": "Brembo"})
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Brembo")

        resp_sku = self.client.get(reverse("catalog:product_list"), {"q": self.product.sku})
        self.assertContains(resp_sku, self.product.name)

        resp_sort = self.client.get(reverse("catalog:product_list"), {"sort": "price_asc", "in_stock": "1", "sale": "1"})
        self.assertEqual(resp_sort.status_code, 200)

    def test_register_login_logout_flow(self):
        client = Client()
        resp = client.post(
            reverse("accounts:register"),
            {
                "username": "yangi_mijoz",
                "first_name": "Sardor",
                "last_name": "Aliyev",
                "phone": "+998901112233",
                "email": "sardor@example.com",
                "password1": "TestPass2026!",
                "password2": "TestPass2026!",
            },
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(User.objects.filter(username="yangi_mijoz").exists())

        # Logout (POST)
        client.post(reverse("accounts:logout"))
        resp_prof = client.get(reverse("accounts:profile"))
        self.assertEqual(resp_prof.status_code, 302)

        # Register with simple 6-char password (must succeed per user requirement)
        resp_simple = client.post(
            reverse("accounts:register"),
            {
                "username": "oddiy_parol",
                "first_name": "Ali",
                "phone": "+998909998877",
                "password1": "123456",
                "password2": "123456",
            },
            follow=True,
        )
        self.assertEqual(resp_simple.status_code, 200)
        self.assertTrue(User.objects.filter(username="oddiy_parol").exists())

        # Verify 5-char password is rejected
        resp_short = client.post(
            reverse("accounts:register"),
            {
                "username": "qisqa_parol",
                "first_name": "Vali",
                "phone": "+998909998866",
                "password1": "12345",
                "password2": "12345",
            },
        )
        self.assertFalse(User.objects.filter(username="qisqa_parol").exists())

        # Login again as sardor
        client.post(reverse("accounts:logout"))
        resp_login = client.post(
            reverse("accounts:login"),
            {"username": "yangi_mijoz", "password": "TestPass2026!"},
            follow=True,
        )
        self.assertEqual(resp_login.status_code, 200)
        self.assertContains(resp_login, "Sardor")

    def test_guest_cart_merge_coupon_and_checkout(self):
        client = Client()
        # Add 2 items as guest via AJAX
        resp = client.post(
            reverse("cart:add", args=[self.product.id]),
            {"quantity": 2},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["ok"])
        self.assertEqual(data["cart"]["cart_count"], 2)

        # Login -> guest cart should merge into user cart
        client.post(
            reverse("accounts:login"),
            {"username": "mijoz", "password": "StrongPassword123!"},
        )
        summary = client.get(reverse("cart:summary")).json()
        self.assertEqual(summary["cart_count"], 2)

        # Apply coupon if eligible
        coupon = Coupon.objects.get(code="AUTO10")
        coupon.min_order_amount = Decimal("0")
        coupon.save()
        client.post(reverse("cart:apply_coupon"), {"coupon_code": "AUTO10"})

        initial_stock = self.product.stock
        # Checkout order
        resp_order = client.post(
            reverse("orders:checkout"),
            {
                "full_name": "Azimjon Test",
                "phone": "+998901234567",
                "region": self.region.id,
                "address": "Yunusobod 4-mavze, 12-uy",
                "comment": "Test buyurtma",
                "payment_method": Order.PAYMENT_ON_DELIVERY,
            },
            follow=True,
        )
        self.assertEqual(resp_order.status_code, 200)
        order = Order.objects.get(user=self.customer)
        self.assertTrue(order.order_number.startswith("AM-"))
        self.assertEqual(order.subtotal, self.product.final_price * 2)
        self.assertGreater(order.discount_amount, 0)
        self.assertEqual(order.coupon_code, "AUTO10")

        # Stock decremented
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, initial_stock - 2)

    def test_favorites_and_review_creation(self):
        client = Client()
        client.force_login(self.customer)

        resp = client.post(
            reverse("favorites:toggle", args=[self.product.id]),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertTrue(resp.json()["added"])
        self.assertTrue(Favorite.objects.filter(user=self.customer, product=self.product).exists())

        # Remove favorite
        resp2 = client.post(
            reverse("favorites:toggle", args=[self.product.id]),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertFalse(resp2.json()["added"])

        # Add review
        old_reviews = self.product.reviews_count
        client.post(
            reverse("reviews:add", args=[self.product.id]),
            {"author_name": "Azimjon", "rating": 5, "comment": "Juda sifatli mahsulot!"},
        )
        self.product.refresh_from_db()
        self.assertEqual(self.product.reviews_count, old_reviews + 1)

    def test_admin_permissions_and_product_upload(self):
        # Regular customer CANNOT access admin
        client = Client()
        client.force_login(self.customer)
        resp = client.get("/admin/catalog/product/")
        self.assertEqual(resp.status_code, 302)

        # Admin CAN add a product with an uploaded image
        admin_client = Client()
        admin_client.force_login(self.admin)
        resp_admin = admin_client.get("/admin/catalog/product/")
        self.assertEqual(resp_admin.status_code, 200)

        cat = Category.objects.first()
        brand = Brand.objects.first()
        resp_add = admin_client.post(
            reverse("admin:catalog_product_add"),
            {
                "name": "Yangi Admin Test Detal",
                "slug": "yangi-admin-test-detal-sku999",
                "sku": "ADM-TEST-999",
                "category": cat.id,
                "brand": brand.id,
                "price": "250000",
                "discount_price": "210000",
                "stock": "15",
                "status": Product.STATUS_ACTIVE,
                "short_description": "Qisqa tavsif",
                "description": "To'liq tavsif",
                "specifications": "{}",
                "compatibility_text": "Cobalt, Gentra",
                "is_active": "on",
                "rating": "0.0",
                "reviews_count": "0",
                "sold_count": "0",
                "image": _make_test_image("adm_part.png"),
                # Inline management formset
                "gallery-TOTAL_FORMS": "0",
                "gallery-INITIAL_FORMS": "0",
                "gallery-MIN_NUM_FORMS": "0",
                "gallery-MAX_NUM_FORMS": "1000",
            },
            follow=True,
        )
        self.assertEqual(resp_add.status_code, 200)
        new_p = Product.objects.get(sku="ADM-TEST-999")
        self.assertTrue(bool(new_p.image))
        # Appears on storefront immediately
        resp_cat = self.client.get(reverse("catalog:search"), {"q": "ADM-TEST-999"})
        self.assertContains(resp_cat, "Yangi Admin Test Detal")

    def test_excel_export_and_import_roundtrip(self):
        xlsx_bytes = export_products_xlsx(Product.objects.all()[:5])
        self.assertGreater(len(xlsx_bytes), 500)
        upload = SimpleUploadedFile(
            "products.xlsx",
            xlsx_bytes,
            content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )
        created, updated, errors = import_products_from_file(upload)
        self.assertEqual(errors, [])
        self.assertEqual(updated, 5)
        self.assertEqual(created, 0)
