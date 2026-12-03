from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
from menu.models import FoodItem
from vendor.models import Vendor

class CartItem(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='cart_items')
    food = models.ForeignKey(FoodItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1), MaxValueValidator(99)])
    class Meta:
        constraints = [models.UniqueConstraint(fields=['user','food'], name='unique_cart_food'), models.CheckConstraint(condition=models.Q(quantity__gte=1, quantity__lte=99), name='cart_quantity_range')]
    @property
    def subtotal(self): return self.food.price * self.quantity

class Order(models.Model):
    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')
    created_at = models.DateTimeField(auto_now_add=True)
    recipient = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    address = models.TextField(max_length=500)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3)
    checkout_key = models.UUIDField(unique=True, editable=False)
    class Meta:
        ordering = ['-created_at','-pk']
    def __str__(self): return f'Order #{self.pk}'

class VendorOrder(models.Model):
    class Status(models.TextChoices):
        PLACED = 'placed', 'Placed'
        ACCEPTED = 'accepted', 'Accepted'
        PREPARING = 'preparing', 'Preparing'
        READY = 'ready', 'Ready'
        DISPATCHED = 'dispatched', 'Dispatched'
        DELIVERED = 'delivered', 'Delivered'
        CANCELLED = 'cancelled', 'Cancelled'
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name='vendor_orders')
    vendor = models.ForeignKey(Vendor, on_delete=models.PROTECT, related_name='orders')
    vendor_name = models.CharField(max_length=50)
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.PLACED)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ['-pk']
        constraints = [models.UniqueConstraint(fields=['order','vendor'], name='unique_vendor_order')]
    @property
    def next_statuses(self):
        transitions = {'placed':['accepted','cancelled'], 'accepted':['preparing','cancelled'], 'preparing':['ready'], 'ready':['dispatched'], 'dispatched':['delivered']}
        return [(value, self.Status(value).label) for value in transitions.get(self.status, [])]
    def __str__(self): return f'{self.order_id} / {self.vendor_name}'

class OrderItem(models.Model):
    vendor_order = models.ForeignKey(VendorOrder, on_delete=models.PROTECT, related_name='items')
    food = models.ForeignKey(FoodItem, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=50)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    @property
    def subtotal(self): return self.unit_price * self.quantity
