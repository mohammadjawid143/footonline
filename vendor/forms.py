from django import forms
from .models import Vendor
from accounts.validators import allow_only_images_validator

class VenderForm(forms.ModelForm):
    vendor_license = forms.ImageField(validators=[allow_only_images_validator], widget=forms.FileInput(attrs={'class': 'btn btn-info'}))
    class Meta:
        model = Vendor
        fields = ['vendor_name', 'vendor_license']
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk and self.instance.vendor_license:
            self.fields['vendor_license'].required = False
