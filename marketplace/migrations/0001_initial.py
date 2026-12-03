from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion as deletion
import django.core.validators as validators

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL), ('menu','0002_integrity'), ('vendor','0002_private_license')]
    operations = [
        migrations.CreateModel(name='CartItem', fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('quantity',models.PositiveIntegerField(default=1,validators=[validators.MinValueValidator(1),validators.MaxValueValidator(99)])),
            ('user',models.ForeignKey(on_delete=deletion.CASCADE,related_name='cart_items',to=settings.AUTH_USER_MODEL)),
            ('food',models.ForeignKey(on_delete=deletion.CASCADE,to='menu.fooditem')),
        ],options={'constraints':[models.UniqueConstraint(fields=('user','food'),name='unique_cart_food'),models.CheckConstraint(condition=models.Q(quantity__gte=1,quantity__lte=99),name='cart_quantity_range')]}),
        migrations.CreateModel(name='Order',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('created_at',models.DateTimeField(auto_now_add=True)),('recipient',models.CharField(max_length=100)),('phone',models.CharField(max_length=30)),('address',models.TextField(max_length=500)),('total',models.DecimalField(max_digits=14,decimal_places=2)),('currency',models.CharField(max_length=3)),('checkout_key',models.UUIDField(editable=False,unique=True)),
            ('customer',models.ForeignKey(on_delete=deletion.PROTECT,related_name='orders',to=settings.AUTH_USER_MODEL)),
        ],options={'ordering':['-created_at','-pk']}),
        migrations.CreateModel(name='VendorOrder',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('vendor_name',models.CharField(max_length=50)),('status',models.CharField(choices=[('placed','Placed'),('accepted','Accepted'),('preparing','Preparing'),('ready','Ready'),('dispatched','Dispatched'),('delivered','Delivered'),('cancelled','Cancelled')],default='placed',max_length=12)),('total',models.DecimalField(max_digits=14,decimal_places=2)),('updated_at',models.DateTimeField(auto_now=True)),
            ('order',models.ForeignKey(on_delete=deletion.PROTECT,related_name='vendor_orders',to='marketplace.order')),('vendor',models.ForeignKey(on_delete=deletion.PROTECT,related_name='orders',to='vendor.vendor')),
        ],options={'ordering':['-pk'],'constraints':[models.UniqueConstraint(fields=('order','vendor'),name='unique_vendor_order')]}),
        migrations.CreateModel(name='OrderItem',fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('title',models.CharField(max_length=50)),('unit_price',models.DecimalField(max_digits=10,decimal_places=2)),('quantity',models.PositiveIntegerField()),
            ('food',models.ForeignKey(blank=True,null=True,on_delete=deletion.SET_NULL,to='menu.fooditem')),('vendor_order',models.ForeignKey(on_delete=deletion.PROTECT,related_name='items',to='marketplace.vendororder')),
        ]),
    ]
