from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Service, WashRecord


class CarwashDashboardTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            username="wash-manager",
            password="A-strong-passphrase-8472",
            is_staff=True,
        )
        self.service = Service.objects.create(
            name="Premium car wash",
            category=Service.Category.CAR,
            price=Decimal("25.50"),
            is_active=True,
        )
        self.client.force_login(self.staff)

    def test_dashboard_summarizes_paid_and_unpaid_records(self):
        WashRecord.objects.create(
            service=self.service,
            quantity=2,
            unit_price=Decimal("25.50"),
            payment_status=WashRecord.PaymentStatus.PAID,
            created_by=self.staff,
        )
        WashRecord.objects.create(
            service=self.service,
            quantity=1,
            unit_price=Decimal("25.50"),
            payment_status=WashRecord.PaymentStatus.PENDING,
            created_by=self.staff,
        )

        response = self.client.get(reverse("carwash:dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_income"], Decimal("51.00"))
        self.assertEqual(response.context["today_income"], Decimal("51.00"))
        self.assertEqual(response.context["month_income"], Decimal("51.00"))
        self.assertEqual(response.context["wash_count"], 2)
        self.assertEqual(response.context["unpaid_count"], 1)
        self.assertContains(response, "Premium car wash")
        self.assertContains(response, "Services &amp; prices")

    def test_default_service_types_are_ready_for_price_setup(self):
        names = set(Service.objects.values_list("name", flat=True))

        self.assertTrue({
            "Car wash",
            "Rug washing",
            "Tricycle wash",
            "Motorcycle wash",
            "Bus wash",
        }.issubset(names))

    def test_recording_a_wash_snapshots_service_price_and_quantity(self):
        response = self.client.post(reverse("carwash:dashboard"), {
            "service": self.service.pk,
            "customer_name": "Amina",
            "quantity": 3,
            "payment_status": WashRecord.PaymentStatus.PAID,
            "notes": "Floor mats included",
        })

        self.assertRedirects(response, reverse("carwash:dashboard"))
        record = WashRecord.objects.get()
        self.assertEqual(record.unit_price, Decimal("25.50"))
        self.assertEqual(record.total_price, Decimal("76.50"))
        self.assertEqual(record.created_by, self.staff)

        self.service.price = Decimal("30.00")
        self.service.save(update_fields=["price"])
        record.refresh_from_db()
        self.assertEqual(record.unit_price, Decimal("25.50"))

    def test_dashboard_requires_staff_access(self):
        self.client.logout()

        response = self.client.get(reverse("carwash:dashboard"))

        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)

    def test_admin_login_uses_jetab_carwash_branding(self):
        self.client.logout()
        response = self.client.get("/admin/login/")

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Jetab Carwash")

    def test_dashboard_filters_by_service_and_payment(self):
        WashRecord.objects.create(
            service=self.service,
            quantity=1,
            unit_price=Decimal("25.50"),
            payment_status=WashRecord.PaymentStatus.PENDING,
            customer_name="Kojo",
            created_by=self.staff,
        )

        response = self.client.get(
            reverse("carwash:dashboard"),
            {"q": "Kojo", "payment": "pending"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["page_obj"].paginator.count, 1)
        self.assertContains(response, "Kojo")
