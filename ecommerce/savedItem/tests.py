from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from productsystem.models import Product
from .models import SavedItem


class SavedItemsViewTests(TestCase):
    def test_saved_items_requires_login(self):
        response = self.client.get(reverse('saved_items'))

        self.assertRedirects(
            response,
            f'{reverse("login")}?next={reverse("saved_items")}',
        )

    def test_saved_items_renders_saved_products(self):
        user = get_user_model().objects.create_user(
            username='saved-items-user',
            password='A-strong-passphrase-8472',
        )
        product = Product.objects.create(
            name='Saved Laptop',
            description='A saved product',
            price='599.99',
            quantity=1,
            image='product_images/saved-laptop.webp',
        )
        SavedItem.objects.create(user=user, product=product)
        self.client.force_login(user)

        response = self.client.get(reverse('saved_items'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Saved Laptop')
        self.assertContains(
            response,
            '/media/product_images/saved-laptop.webp',
        )
        self.assertContains(response, '/static/css/products.css')
        self.assertContains(response, 'saved-grid')

    def test_empty_saved_items_page_offers_a_product_browse_link(self):
        user = get_user_model().objects.create_user(
            username='empty-saved-items-user',
            password='A-strong-passphrase-8472',
        )
        self.client.force_login(user)

        response = self.client.get(reverse('saved_items'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Nothing saved yet')
        self.assertContains(response, reverse('product_list'))

    def test_save_and_remove_item_from_product_list(self):
        user = get_user_model().objects.create_user(
            username='save-flow-user',
            password='A-strong-passphrase-8472',
        )
        product = Product.objects.create(
            name='Save Flow Laptop',
            description='A product for save flow',
            price='699.99',
            quantity=2,
        )
        self.client.force_login(user)
        save_url = reverse('save_item', args=[product.pk])

        response = self.client.post(save_url, {'next': reverse('product_list')})

        self.assertRedirects(response, reverse('product_list'))
        self.assertTrue(SavedItem.objects.filter(user=user, product=product).exists())
        self.assertContains(self.client.get(reverse('product_list')), 'Remove Save Flow Laptop')

        response = self.client.post(
            reverse('remove_saved_item', args=[product.pk]),
            {'next': reverse('product_list')},
        )

        self.assertRedirects(response, reverse('product_list'))
        self.assertFalse(SavedItem.objects.filter(user=user, product=product).exists())
