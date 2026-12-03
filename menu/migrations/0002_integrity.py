from decimal import Decimal
from django.db import migrations, models
from django.db.models.functions import Lower
import django.core.validators

def validate_existing(apps, schema_editor):
    Food = apps.get_model('menu','FoodItem')
    Category = apps.get_model('menu','Category')
    if Food.objects.filter(price__lte=0).exists():
        raise RuntimeError('Correct non-positive food prices before migrating.')
    if Food.objects.exclude(vendor_id=models.F('category__vendor_id')).exists():
        raise RuntimeError('Correct cross-vendor food/category relationships before migrating.')
    duplicates = Category.objects.annotate(normalized=Lower('Category_name')).values('vendor_id','normalized').annotate(n=models.Count('id')).filter(n__gt=1)
    if duplicates.exists():
        raise RuntimeError('Rename duplicate categories per vendor before migrating.')

class Migration(migrations.Migration):
    dependencies = [('menu','0001_initial')]
    operations = [
        migrations.RunPython(validate_existing, migrations.RunPython.noop),
        migrations.AlterField(model_name='category', name='Category_name', field=models.CharField(max_length=50)),
        migrations.AlterField(model_name='category', name='slug', field=models.SlugField(max_length=100, unique=True, allow_unicode=True, blank=True)),
        migrations.AlterField(model_name='fooditem', name='slug', field=models.SlugField(max_length=100, unique=True, allow_unicode=True, blank=True)),
        migrations.AlterField(model_name='fooditem', name='price', field=models.DecimalField(max_digits=10, decimal_places=2, validators=[django.core.validators.MinValueValidator(Decimal('0.01'))])),
        migrations.AddConstraint(model_name='category', constraint=models.UniqueConstraint(Lower('Category_name'), 'vendor', name='unique_category_per_vendor_ci')),
        migrations.AddConstraint(model_name='fooditem', constraint=models.CheckConstraint(condition=models.Q(price__gt=0), name='food_price_positive')),
    ]
