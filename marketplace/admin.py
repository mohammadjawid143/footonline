from django.contrib import admin
from .models import CartItem, Order, VendorOrder, OrderItem

class ReadOnlyAdmin(admin.ModelAdmin):
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False

@admin.register(Order)
class OrderAdmin(ReadOnlyAdmin):
    list_display = ('id','customer','total','currency','created_at')
    search_fields = ('customer__email','recipient')

@admin.register(VendorOrder)
class VendorOrderAdmin(ReadOnlyAdmin):
    list_display = ('id','order','vendor','status','total')
    list_filter = ('status',)

admin.site.register(OrderItem, ReadOnlyAdmin)
admin.site.register(CartItem, ReadOnlyAdmin)
