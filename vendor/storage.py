import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.urls import reverse
from django.utils.deconstruct import deconstructible

@deconstructible
class PrivateLicenseStorage(FileSystemStorage):
    @property
    def base_location(self):
        return settings.PRIVATE_MEDIA_ROOT
    @property
    def location(self):
        return os.path.abspath(self.base_location)
    def url(self, name):
        return reverse('private_license', kwargs={'name': name})
