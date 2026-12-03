from django.contrib import admin
from vendor.models import Vendor

# Register your models here.

class VendorAdmin(admin.ModelAdmin):
    list_display = ('user', 'vendor_name', 'is_approved', 'created_at')
    def get_readonly_fields(self, request, obj=None):
        return ('user','user_profile') if obj else ()
    list_display_links = ('user', 'vendor_name')
admin.site.register(Vendor, VendorAdmin)