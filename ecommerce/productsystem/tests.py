import re

from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model

from .models import Order, OrderItem, Product


class AuthenticationTests(TestCase):
    def test_signup_creates_and_logs_in_user(self):
        response = self.client.post(
            reverse("signup"),
            {
                "username": "newcustomer",
                "email": "newcustomer@example.com",
                "password1": "A-strong-passphrase-8472",
                "password2": "A-strong-passphrase-8472",
            },
            follow=True,
        )

        self.assertRedirects(response, reverse("product_list"))
        self.assertContains(response, "Your account is ready. You are now signed in.")
        self.assertContains(response, "data-toast-region")
        self.assertTrue(
            get_user_model().objects.filter(username="newcustomer").exists()
        )
        self.assertEqual(
            get_user_model().objects.get(username="newcustomer").email,
            "newcustomer@example.com",
        )
        self.assertIn("_auth_user_id", self.client.session)

    def test_signup_rejects_external_next_url(self):
        response = self.client.post(reverse("signup"), {
            "username": "safeuser",
            "email": "safeuser@example.com",
            "password1": "A-strong-passphrase-8472",
            "password2": "A-strong-passphrase-8472",
            "next": "https://example.com/",
        })

        self.assertRedirects(response, reverse("product_list"))

    def test_login_and_logout(self):
        user = get_user_model().objects.create_user(
            username="returningcustomer",
            password="A-strong-passphrase-8472",
        )

        response = self.client.post(
            reverse("login"),
            {
                "username": user.username,
                "password": "A-strong-passphrase-8472",
            },
            follow=True,
        )
        self.assertRedirects(response, reverse("product_list"))
        self.assertContains(response, "You are now signed in.")
        self.assertContains(response, "data-toast-region")
        self.assertIn("_auth_user_id", self.client.session)

        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("product_list"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_failed_login_shows_error_toast(self):
        response = self.client.post(reverse("login"), {
            "username": "not-a-user",
            "password": "incorrect",
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "We couldn&#x27;t sign you in.")
        self.assertContains(response, 'class="toast toast-error"')

    def test_login_page_links_to_password_reset(self):
        response = self.client.get(reverse("login"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("password_reset"))
        self.assertContains(response, "Forgot your password?")


class PasswordResetTests(TestCase):
    def test_password_reset_flow_updates_the_password(self):
        user = get_user_model().objects.create_user(
            username="reset-customer",
            email="reset-customer@example.com",
            password="Old-strong-passphrase-8472",
        )

        response = self.client.post(
            reverse("password_reset"),
            {"email": user.email},
        )

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("Reset your Nova Tech password", mail.outbox[0].subject)
        match = re.search(
            r"http://testserver(/accounts/reset/[^\s]+)",
            mail.outbox[0].body,
        )
        self.assertIsNotNone(match)

        response = self.client.get(match.group(1), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Choose a new password")
        confirm_path = response.wsgi_request.path

        response = self.client.post(confirm_path, {
            "new_password1": "New-strong-passphrase-8472",
            "new_password2": "New-strong-passphrase-8472",
        })

        self.assertRedirects(response, reverse("password_reset_complete"))
        user.refresh_from_db()
        self.assertTrue(user.check_password("New-strong-passphrase-8472"))

    def test_unknown_email_does_not_send_reset_mail(self):
        response = self.client.post(
            reverse("password_reset"),
            {"email": "nobody@example.com"},
        )

        self.assertRedirects(response, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)


class ProductFlowTests(TestCase):
    def setUp(self):
        self.product = Product.objects.create(
            name="Test Laptop",
            description="A test product",
            price="999.99",
            quantity=3,
            color="Silver",
        )

    def test_product_list(self):
        response = self.client.get(reverse("product_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")
        self.assertContains(response, "₦999.99")

    def test_homepage_displays_product_catalog(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")

    def test_product_search_matches_name_case_insensitively(self):
        response = self.client.get(reverse("product_list"), {"q": "test lApToP"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")
        self.assertEqual(len(response.context["products"]), 1)

    def test_product_search_matches_description(self):
        response = self.client.get(reverse("product_list"), {"q": "test product"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")

    def test_product_search_shows_empty_state(self):
        response = self.client.get(reverse("product_list"), {"q": "not found"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No products match")

    def test_product_detail(self):
        response = self.client.get(reverse("product_detail", args=[self.product.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test Laptop")

    def test_create_product(self):
        response = self.client.post(reverse("product_create"), {
            "name": "New Phone",
            "description": "A new smartphone",
            "price": "499.99",
            "quantity": 5,
            "color": "Blue",
        })
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Product.objects.filter(name="New Phone").exists())

    def test_edit_product(self):
        response = self.client.post(reverse("product_edit", args=[self.product.pk]), {
            "name": "Updated Laptop",
            "description": "Updated description",
            "price": "1099.99",
            "quantity": 4,
            "color": "Black",
        })
        self.assertEqual(response.status_code, 302)
        self.product.refresh_from_db()
        self.assertEqual(self.product.name, "Updated Laptop")

    def test_product_form_labels_price_in_naira(self):
        response = self.client.get(reverse("product_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Price (NGN)")

    def test_delete_product(self):
        response = self.client.post(reverse("product_delete", args=[self.product.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_add_to_cart(self):
        response = self.client.post(
            reverse("add_to_cart", args=[self.product.pk]),
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.session["cart"][str(self.product.pk)], 1)
        self.assertContains(response, "Test Laptop added to cart.")
        self.assertContains(response, "data-toast-region")

    def test_cart_displays_product_thumbnail_fallback(self):
        session = self.client.session
        session["cart"] = {str(self.product.pk): 1}
        session.save()

        response = self.client.get(reverse("cart_detail"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "cart-product-thumb")
        self.assertContains(response, "cart-placeholder")


class OrderFlowTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="buyer",
            password="A-strong-passphrase-8472",
        )
        self.product = Product.objects.create(
            name="Order Test Device",
            description="A device for checkout tests",
            price="999.99",
            quantity=3,
            color="Black",
        )
        self.client.force_login(self.user)
        session = self.client.session
        session["cart"] = {str(self.product.pk): 2}
        session.save()
        self.delivery_details = {
            "full_name": "Test Buyer",
            "email": "buyer@example.com",
            "phone": "+2348000000000",
            "shipping_address": "1 Test Street",
            "city": "Lagos",
            "postal_code": "100001",
        }

    def test_checkout_creates_order_reduces_stock_and_clears_cart(self):
        response = self.client.post(reverse("checkout"), self.delivery_details)

        order = Order.objects.get(user=self.user)
        self.assertRedirects(response, reverse("order_detail", args=[order.pk]))
        self.assertEqual(order.total, Product.objects.get(pk=self.product.pk).price * 2)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.get().product_name, self.product.name)
        self.assertEqual(Product.objects.get(pk=self.product.pk).quantity, 1)
        self.assertNotIn("cart", self.client.session)

    def test_checkout_requires_login(self):
        client = self.client_class()
        response = client.get(reverse("checkout"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_checkout_does_not_create_order_when_stock_is_insufficient(self):
        self.product.quantity = 1
        self.product.save(update_fields=["quantity"])

        response = self.client.post(reverse("checkout"), self.delivery_details)

        self.assertRedirects(response, reverse("cart_detail"))
        self.assertFalse(Order.objects.filter(user=self.user).exists())
        self.assertEqual(Product.objects.get(pk=self.product.pk).quantity, 1)
        self.assertIn("cart", self.client.session)

    def test_order_history_only_shows_the_signed_in_users_orders(self):
        other_user = get_user_model().objects.create_user(
            username="otherbuyer",
            password="A-strong-passphrase-8472",
        )
        other_order = Order.objects.create(
            user=other_user,
            full_name="Other Buyer",
            email="other@example.com",
            phone="+2348000000001",
            shipping_address="2 Other Street",
            city="Abuja",
            total="100.00",
        )
        OrderItem.objects.create(
            order=other_order,
            product=self.product,
            product_name=self.product.name,
            unit_price=self.product.price,
            quantity=1,
        )

        response = self.client.get(reverse("order_history"))
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, f"Order #{other_order.pk}")
        self.assertEqual(
            self.client.get(reverse("order_detail", args=[other_order.pk])).status_code,
            404,
        )
