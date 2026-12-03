from decimal import Decimal
from uuid import uuid4
from django.db import models
from django.db.models.functions import Lower
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.utils.text import slugify
from vendor.models import Vendor


def unique_slug(value):
    return f"{slugify(value, allow_unicode=True)[:60] or 'item'}-{uuid4().hex}"

class Category(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    Category_name = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, blank=True)
    description = models.TextField(max_length=250, blank=True)
    create_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name = 'category'
        verbose_name_plural = 'categories'
        constraints = [models.UniqueConstraint(Lower('Category_name'), 'vendor', name='unique_category_per_vendor_ci')]
    def save(self, *args, **kwargs):
        if not self.slug: self.slug = unique_slug(self.Category_name)
        super().save(*args, **kwargs)
    def __str__(self): return self.Category_name

class FoodItem(models.Model):
    vendor = models.ForeignKey(Vendor, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    food_title = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100, unique=True, allow_unicode=True, blank=True)
    description = models.TextField(max_length=250, blank=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])
    image = models.ImageField(upload_to='foodimages')
    is_available = models.BooleanField(default=True)
    create_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(price__gt=0), name='food_price_positive')]
    def clean(self):
        if self.vendor_id and self.category_id and self.category.vendor_id != self.vendor_id:
            raise ValidationError({'category':'Category must belong to this vendor.'})
    def save(self, *args, **kwargs):
        self.clean()
        if not self.slug: self.slug = unique_slug(self.food_title)
        super().save(*args, **kwargs)
    def __str__(self): return self.food_title
