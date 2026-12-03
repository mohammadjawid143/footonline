from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [('menu', '0002_integrity')]

    operations = [
        migrations.AlterModelOptions(
            name='category',
            options={
                'verbose_name': 'category',
                'verbose_name_plural': 'categories',
            },
        ),
    ]
