from django import forms
from .models import Category, FoodItem
from accounts.validators import allow_only_images_validator

class Form(forms.ModelForm):
    class Meta:
        model = Category
        fields = ('Category_name','description')
    def __init__(self, *args, vendor, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.vendor = vendor
    def clean_Category_name(self):
        name = self.cleaned_data['Category_name'].strip()
        if Category.objects.filter(vendor=self.instance.vendor, Category_name__iexact=name).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('You already have a category with this name.')
        return name

class FoodItemForm(forms.ModelForm):
    image = forms.ImageField(validators=[allow_only_images_validator])
    class Meta:
        model = FoodItem
        fields = ['category','food_title','description','price','image','is_available']
    def __init__(self, *args, vendor, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.vendor = vendor
        self.fields['category'].queryset = Category.objects.filter(vendor=vendor)
        if self.instance.pk and self.instance.image:
            self.fields['image'].required = False
