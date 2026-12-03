from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User, UserProfile

@receiver(post_save, sender=User)
def ensure_profile(sender, instance, raw=False, **kwargs):
    if not raw:
        UserProfile.objects.get_or_create(user=instance)
