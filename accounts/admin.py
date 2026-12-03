from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import BaseUserCreationForm, UserChangeForm
from .models import User, UserProfile

class CreationForm(BaseUserCreationForm):
    class Meta:
        model = User
        fields = ('email','username','first_name','last_name')

class ChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = '__all__'

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    form = ChangeForm
    add_form = CreationForm
    list_display = ('email','first_name','last_name','username','role','is_active')
    ordering = ('-date_joined',)
    search_fields = ('email','username','first_name','last_name')
    filter_horizontal = ()
    list_filter = ('is_active','is_staff','role')
    fieldsets = ((None, {'fields': ('email','password')}), ('Personal', {'fields': ('username','first_name','last_name','phone_number','role')}), ('Access', {'fields': ('is_active','is_staff','is_admin','is_superadmin','email_verified')}))
    add_fieldsets = ((None, {'classes': ('wide',), 'fields': ('email','username','first_name','last_name','password1','password2')}),)

@admin.register(UserProfile)
class ProfileAdmin(admin.ModelAdmin):
    def get_readonly_fields(self, request, obj=None): return ('user',) if obj else ()
