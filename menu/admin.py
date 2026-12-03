from django.contrib import admin
from .models import Category, FoodItem

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('Category_name','vendor','updated_at')
    search_fields = ('Category_name','vendor__vendor_name')
    def get_readonly_fields(self, request, obj=None): return ('slug','vendor') if obj else ('slug',)

@admin.register(FoodItem)
class FoodItemAdmin(admin.ModelAdmin):
    list_display = ('food_title','category','vendor','price','is_available','updated_at')
    search_fields = ('food_title','category__Category_name')
    list_filter = ('is_available',)
    def get_readonly_fields(self, request, obj=None): return ('slug','vendor') if obj else ('slug',)
