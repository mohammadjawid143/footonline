from django.db import migrations, models
from django.db.models.functions import Lower

def prepare_users(apps, schema_editor):
    User = apps.get_model('accounts','User')
    if User.objects.annotate(normalized=Lower('email')).values('normalized').annotate(n=models.Count('pk')).filter(n__gt=1).exists():
        raise RuntimeError('Resolve case-insensitive duplicate email addresses before migrating.')
    User.objects.filter(is_active=True).update(email_verified=True)

class Migration(migrations.Migration):
    dependencies = [('accounts','0003_remove_userprofile_address_line_1_and_more')]
    operations = [migrations.AddField(model_name='user', name='email_verified', field=models.BooleanField(default=False)), migrations.RunPython(prepare_users,migrations.RunPython.noop), migrations.AddConstraint(model_name='user', constraint=models.UniqueConstraint(Lower('email'),name='unique_email_ci'))]
