from django.db import migrations, models
import vendor.storage

class Migration(migrations.Migration):
    dependencies = [('vendor', '0001_initial')]
    operations = [migrations.AlterField(model_name='vendor', name='vendor_license', field=models.ImageField(upload_to='vendor/license', storage=vendor.storage.PrivateLicenseStorage()))]
