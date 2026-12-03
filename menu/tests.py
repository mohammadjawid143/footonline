from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.models import User
from vendor.models import Vendor
from .models import Category, FoodItem


class MenuIntegrityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.vendors = []
        for name in ('alpha', 'beta'):
            user = User.objects.create_user(
                first_name=name, last_name='Example', username=name,
                email=f'{name}@example.com', password=None,
            )
            user.role = User.VENDOR
            user.save(update_fields=['role'])
            cls.vendors.append(Vendor.objects.create(
                user=user, user_profile=user.userprofile, vendor_name=name,
                vendor_license=f'vendor/license/{name}.png',
            ))
        cls.category = Category.objects.create(vendor=cls.vendors[0], Category_name='Pizza')

    def test_category_uniqueness_is_case_insensitive_and_vendor_scoped(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Category.objects.create(vendor=self.vendors[0], Category_name='pizza')
        other = Category.objects.create(vendor=self.vendors[1], Category_name='Pizza')
        self.assertNotEqual(self.category.slug, other.slug)

    def test_food_cannot_use_another_vendors_category(self):
        with self.assertRaises(ValidationError):
            FoodItem.objects.create(
                vendor=self.vendors[1], category=self.category,
                food_title='Pizza', price=Decimal('12.50'), image='foodimages/pizza.png',
            )
        self.assertFalse(FoodItem.objects.exists())

    def test_food_price_must_be_positive_at_database_level(self):
        for price in (Decimal('0.00'), Decimal('-1.00')):
            with self.subTest(price=price):
                with self.assertRaises(IntegrityError), transaction.atomic():
                    FoodItem.objects.create(
                        vendor=self.vendors[0], category=self.category,
                        food_title='Pizza', price=price, image='foodimages/pizza.png',
                    )
        self.assertFalse(FoodItem.objects.exists())

    def test_food_slugs_remain_unique_and_stable(self):
        def make_food():
            return FoodItem.objects.create(
                vendor=self.vendors[0], category=self.category,
                food_title='Pizza', price=Decimal('12.50'), image='foodimages/pizza.png',
            )
        first, second = make_food(), make_food()
        original = first.slug
        self.assertNotEqual(original, second.slug)
        first.food_title = 'New title'
        first.save()
        first.refresh_from_db()
        self.assertEqual(first.slug, original)
