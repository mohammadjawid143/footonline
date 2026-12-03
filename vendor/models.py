from django.db import models
from django.core.exceptions import ValidationError
from accounts.models import User, UserProfile
from .storage import PrivateLicenseStorage

# Create your models here.
class Vendor(models.Model):
    user = models.OneToOneField(User, related_name='user', on_delete=models.CASCADE)
    user_profile = models.OneToOneField(UserProfile, related_name='userprofile', on_delete=models.CASCADE)
    vendor_name = models.CharField(max_length=50)
    vendor_license = models.ImageField(upload_to='vendor/license', storage=PrivateLicenseStorage())
    is_approved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)
    def clean(self):
        if self.user_id and self.user_profile_id and self.user_profile.user_id != self.user_id:
            raise ValidationError({"user_profile": "Profile must belong to the vendor account."})
    def __str__(self):
        return self.vendor_name