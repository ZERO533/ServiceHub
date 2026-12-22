from django.test import TestCase
from accounts.models import User
from marketplace.models import Category
from .models import Order, OrderItem, Product


class OrderTests(TestCase):
    def setUp(self):
        self.customer = User.objects.create_user("buyer", password="safe-password")
        self.merchant = User.objects.create_user("shop", password="safe-password", role="merchant")
        category = Category.objects.get(slug="grocery-delivery")
        self.product = Product.objects.create(
            merchant=self.merchant, category=category, name="Rice", unit_price=60
        )

    def test_order_total_is_calculated(self):
        order = Order.objects.create(
            customer=self.customer,
            merchant=self.merchant,
            delivery_address="1 Main Road",
            delivery_pin_code="110001",
        )
        OrderItem.objects.create(order=order, product=self.product, quantity=2, unit_price=60)
        order.recalculate()
        order.save()
        self.assertEqual(order.total, 120)

    def test_customer_can_place_order(self):
        self.client.login(username="buyer", password="safe-password")
        response = self.client.post(
            f"/orders/new/{self.product.pk}/",
            {"delivery_address": "1 Main Road", "delivery_pin_code": "110001", "quantity": 1},
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.count(), 1)
