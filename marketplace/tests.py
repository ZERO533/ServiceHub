from django.test import TestCase
from accounts.models import User
from .models import Category, Service


class MarketplaceTests(TestCase):
    def test_india_category_seeded(self):
        self.assertEqual(Category.objects.count(), 30)

    def test_home_lists_active_services(self):
        provider = User.objects.create_user("provider", password="safe-password", role="provider")
        category = Category.objects.create(name="Repair", slug="repair")
        Service.objects.create(
            provider=provider,
            category=category,
            title="Fix a tap",
            description="Quick repair",
            price=30,
            city="Springfield",
        )
        response = self.client.get("/")
        self.assertContains(response, "Fix a tap")
